"""Reconstruct pinned public FLEURS fixtures locally; release contains no audio."""
import argparse
from collections import defaultdict
import hashlib
import io
import json
from pathlib import Path
import wave


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--fixture', choices=('quality-2000', 'timing-24', 'short-32', 'long-32'), required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    here = Path(__file__).resolve().parents[1]
    index = [json.loads(line) for line in (here / 'fixtures' / (a.fixture + '.jsonl')).read_text().splitlines()]
    if a.fixture == 'long-32':
        pool = {r['sample_id']: r for r in map(json.loads, (here / 'fixtures/quality-2000.jsonl').read_text().splitlines())}
        ids = set(part for row in index for part in row['parts'])
        selected = [pool[sid] for sid in sorted(ids)]
    else:
        selected = index
    a.out.mkdir(parents=True, exist_ok=False)
    (a.out / 'audio').mkdir()
    from huggingface_hub import hf_hub_download
    import pyarrow.parquet as pq
    import soundfile as sf
    groups = defaultdict(list)
    for row in selected:
        groups[row['source_revision'], row['source_shard']].append(row)
    records = {}
    for (revision, shard), wanted in groups.items():
        source = hf_hub_download('google/fleurs', shard, repo_type='dataset', revision=revision)
        table = pq.read_table(source)
        for meta in wanted:
            row = table.slice(meta['source_row'], 1).to_pylist()[0]
            text = row.get('raw_transcription') or row['transcription']
            if hashlib.sha256(text.encode()).hexdigest() != meta['reference_text_sha256']:
                raise ValueError('Reference integrity mismatch: ' + meta['sample_id'])
            audio, rate = sf.read(io.BytesIO(row['audio']['bytes']), dtype='float32')
            if rate != 16000 or audio.ndim != 1:
                raise ValueError('Expected mono 16-kHz source audio')
            target = a.out / 'audio' / (meta['audio_sha256'] + '.wav')
            sf.write(target, audio, rate, subtype='PCM_16')
            if sha(target) != meta['audio_sha256']:
                raise ValueError('Audio integrity mismatch: ' + meta['sample_id'])
            records[meta['sample_id']] = {**meta, 'text': text, 'audio_path': str(target.resolve())}
        del table
    if a.fixture == 'long-32':
        output = []
        for meta in index:
            parts = [records[sid] for sid in meta['parts']]
            chunks = []
            for part in parts:
                with wave.open(part['audio_path'], 'rb') as stream:
                    chunks.append(stream.readframes(stream.getnframes()))
            pcm = (b'\0' * (5120 * 2)).join(chunks)
            path = a.out / 'audio' / (meta['audio_sha256'] + '.wav')
            with wave.open(str(path), 'wb') as stream:
                stream.setnchannels(1); stream.setsampwidth(2); stream.setframerate(16000)
                stream.writeframes(pcm)
            text = ' '.join(row['text'] for row in parts)
            if sha(path) != meta['audio_sha256'] or len(pcm) // 2 != meta['frames']:
                raise ValueError('Long-fixture integrity mismatch')
            if hashlib.sha256(text.encode()).hexdigest() != meta['reference_text_sha256']:
                raise ValueError('Long-reference integrity mismatch')
            output.append({**meta, 'text': text, 'audio_path': str(path.resolve())})
    else:
        output = [records[row['sample_id']] for row in index]
    out = a.out / 'manifest.jsonl'
    with out.open('x') as f:
        for row in output:
            f.write(json.dumps(row, ensure_ascii=False) + '\n')
    print(json.dumps({'recordings': len(output), 'manifest': str(out)}))


if __name__ == '__main__':
    main()
