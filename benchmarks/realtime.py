"""Measure local Voxtral Realtime WebSocket sessions on pinned public fixtures."""

import argparse
import asyncio
import base64
import json
import re
import statistics
import time
import wave
from pathlib import Path

from websockets.asyncio.client import connect


def words(text):
    return re.findall(r"\w+(?:[.,]\d+)?", text.casefold())


def distance(reference, prediction):
    previous = list(range(len(prediction) + 1))
    for i, left in enumerate(reference, 1):
        row = [i]
        for j, right in enumerate(prediction, 1):
            row.append(min(row[-1] + 1, previous[j] + 1, previous[j - 1] + (left != right)))
        previous = row
    return previous[-1]


def read_pcm(row):
    with wave.open(row["audio_path"], "rb") as source:
        if (source.getnchannels(), source.getsampwidth(), source.getframerate()) != (1, 2, 16000):
            raise ValueError("Expected 16 kHz mono PCM16")
        if source.getnframes() != row["frames"]:
            raise ValueError("Frame count differs from fixture index")
        return source.readframes(source.getnframes())


async def transcribe(row, args):
    metrics = {"id": row["sample_id"], "language": row["language"], "status": "failed"}
    opened = time.perf_counter()
    try:
        pcm = read_pcm(row)
        duration = len(pcm) / 32000
        async with asyncio.timeout(args.timeout):
            async with connect(args.url, max_size=16 * 1024 ** 2, proxy=None) as socket:
                created = json.loads(await socket.recv())
                if created["type"] != "session.created":
                    raise ValueError("Expected session.created")
                await socket.send(json.dumps({"type": "session.update", "model": args.model}))
                if args.backend == "vllm":
                    await socket.send(json.dumps({"type": "input_audio_buffer.commit"}))
                start = time.perf_counter()
                sender_lateness = 0
                final_commit = None

                async def send_audio():
                    nonlocal sender_lateness, final_commit
                    for offset in range(0, len(pcm), 2560):
                        chunk = pcm[offset:offset + 2560]
                        due = start + (offset + len(chunk)) / 32000
                        if args.paced:
                            await asyncio.sleep(max(0, due - time.perf_counter()))
                        await socket.send(json.dumps({
                            "type": "input_audio_buffer.append",
                            "audio": base64.b64encode(chunk).decode("ascii"),
                        }))
                        if args.paced:
                            sender_lateness = max(sender_lateness, time.perf_counter() - due)
                    await socket.send('{"type":"input_audio_buffer.commit","final":true}')
                    final_commit = time.perf_counter()

                sender = asyncio.create_task(send_audio())
                first = None
                try:
                    async for message in socket:
                        arrived = time.perf_counter()
                        event = json.loads(message)
                        kind = event["type"]
                        if kind in {"transcription.delta", "conversation.item.input_audio_transcription.delta"}:
                            if first is None and event.get("delta", "").strip():
                                first = arrived - start
                        elif kind in {"transcription.done", "conversation.item.input_audio_transcription.completed"}:
                            await sender
                            if arrived < final_commit:
                                raise ValueError("Final text arrived before the final commit")
                            text = event.get("text", event.get("transcript", ""))
                            reference = words(row["text"])
                            metrics.update(
                                status="completed",
                                audio_seconds=duration,
                                elapsed_seconds=arrived - start,
                                admission_seconds=start - opened,
                                first_text_s=first,
                                finalization_s=arrived - start - duration if args.paced else None,
                                max_sender_lateness_s=sender_lateness if args.paced else None,
                                reference_words=len(reference),
                                word_errors=distance(reference, words(text)),
                                empty=not text.strip(),
                            )
                            return metrics
                        elif kind == "error":
                            raise RuntimeError("Server reported an error")
                    raise EOFError("Connection closed before final text")
                finally:
                    sender.cancel()
                    await asyncio.gather(sender, return_exceptions=True)
    except Exception as error:
        metrics.update(status="failed", error_type=type(error).__name__)
    return metrics


async def measure(rows, args):
    start = time.perf_counter()
    results = []
    journal = args.out.with_suffix(".jsonl")
    with journal.open("x", buffering=1) as stream:
        async def record(row):
            result = await transcribe(row, args)
            stream.write(json.dumps(result) + "\n")
            return result

        for offset in range(0, len(rows), args.streams):
            cohort = rows[offset:offset + args.streams]
            results.extend(await asyncio.gather(*(record(row) for row in cohort)))
    wall = time.perf_counter() - start
    good = [row for row in results if row["status"] == "completed"]
    duration = sum(row["audio_seconds"] for row in good)
    latency = [row["finalization_s"] for row in good if row["finalization_s"] is not None]
    counts = {}
    for row in good:
        stats = counts.setdefault(row["language"], {"reference_words": 0, "word_errors": 0, "empty": 0})
        for key in stats:
            stats[key] += row[key]
    for stats in counts.values():
        total = stats["reference_words"]
        stats["wer_percent"] = 100 * stats["word_errors"] / total if total else None
    return {
        "backend": args.backend, "streams": args.streams, "paced": args.paced,
        "attempted": len(rows), "completed": len(good), "failed": len(rows) - len(good),
        "wall_seconds": wall,
        "audio_seconds_per_wall_second": duration / wall if len(good) == len(rows) else None,
        "completed_audio_seconds_per_wall_second": duration / wall,
        "p95_finalization_s": statistics.quantiles(latency, n=100, method="inclusive")[94]
        if len(latency) > 1 else latency[0] if latency else None,
        "quality_completed_only": counts,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--backend", choices=["llama", "vllm"], required=True)
    parser.add_argument("--url", required=True)
    parser.add_argument("--model", default="voxtral")
    parser.add_argument("--streams", type=int, default=8)
    parser.add_argument("--count", type=int)
    parser.add_argument("--paced", action="store_true")
    parser.add_argument("--timeout", type=float, default=75)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    rows = [json.loads(line) for line in args.manifest.read_text().splitlines() if line.strip()]
    if args.streams < 1 or args.timeout <= 0 or args.out.suffix != ".json":
        parser.error("Use positive streams/timeout and an output ending in .json")
    if not rows or len({row["sample_id"] for row in rows}) != len(rows):
        parser.error("Expected a nonempty manifest with unique IDs")
    if args.count is not None:
        if not 1 <= args.count <= len(rows):
            parser.error("Count must select a nonempty manifest prefix")
        rows = rows[:args.count]
    if args.out.exists():
        raise FileExistsError(args.out)
    result = asyncio.run(measure(rows, args))
    with args.out.open("x") as output:
        json.dump(result, output, indent=2)
    print(json.dumps(result))
    raise SystemExit(bool(result["failed"]))


if __name__ == "__main__":
    main()
