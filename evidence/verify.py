#!/usr/bin/env python3
"""Check the Apollo listening edition with the Python standard library.

Default checks local media and SHA256SUMS.txt. Use --scene gone for one
excerpt. --remote requests its original sample ranges. --restore-raw saves
verified WAV cuts next to the web MP3s. No files are overwritten.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import time
import urllib.request
import wave

ROOT = Path(__file__).resolve().parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(value, reason):
    if not value:
        raise ValueError(reason)


def local(root, folder, scene, allow_absent=False):
    """Check all audio formats carried by this edition and any restored WAVs."""
    title = scene['slug']
    require(re.fullmatch(r'[a-z0-9-]+', title), 'Invalid scene name')
    for t in scene['tracks']:
        require(t['slug'] == title, 'Mismatched scene')
        stem = title + '-s%02d' % t['slot']
        require(t['raw'] == stem+'-raw.wav' and t['clean'] == stem+'-clean.mp3', 'Unexpected audio path')
        path = folder / t['raw']
        if path.exists() or ('kbps' not in t and not allow_absent):
            require(sha(path.read_bytes()) == t['wav_sha256'], str(path)+' WAV digest')
            with wave.open(str(path), 'rb') as f:
                shape = (f.getnchannels(), f.getsampwidth(), f.getframerate(), f.getnframes())
                require(shape == (1, 2, t['sr'], t['i1']-t['i0']), str(path)+' sample format')
                require(sha(f.readframes(f.getnframes())) == t['pcm_sha256'], str(path)+' PCM digest')
        require(t['byte0'] == t['header'] + 2*t['i0'] and t['byte1']+1 == t['header']+2*t['i1'],
                str(path)+' byte offsets')
        require(sha((folder / t['clean']).read_bytes()) == t['clean_sha256'], title+' MP3 digest')
    for pair in scene['mixes']:
        name = title+'-L%02d-R%02d.mp3' % (pair['left'], pair['right'])
        slots = {t['slot'] for t in scene['tracks']}
        require(pair['left'] in slots and pair['right'] in slots and pair['left'] != pair['right'], 'Invalid mix')
        if 'file' not in pair:
            require(set(pair)=={'left','right'}, 'Invalid virtual pair')
            continue
        require(pair['file'] == name, 'Unexpected stereo path')
        require(sha((folder / name).read_bytes()) == pair['mix_sha256'], title+' stereo digest')


def check_manifest():
    rows = (ROOT / 'SHA256SUMS.txt').read_text('utf-8').splitlines()
    require(rows, 'Empty release manifest')
    for line in rows:
        digest, name = line.split('  ', 1)
        path = (ROOT / name).resolve()
        require(ROOT in path.parents and sha(path.read_bytes()) == digest, 'Digest failed for '+name)
    print('All', len(rows), 'manifest entries verified.')


def save_original(t, data):
    path = ROOT / 'clips' / t['slug'] / t['raw']
    require(path.resolve().is_relative_to((ROOT/'clips').resolve()) and ROOT in path.resolve().parents,
            'Output outside clips')
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as v:
        v.setnchannels(1)
        v.setsampwidth(2)
        v.setframerate(t['sr'])
        v.writeframes(data)
    wav = buf.getvalue()
    require(sha(wav) == t['wav_sha256'], 'Reconstructed WAV differs')
    if path.exists():
        require(sha(path.read_bytes()) == t['wav_sha256'], 'Refusing overwrite '+str(path))
    else:
        with path.open('xb') as f:
            f.write(wav)


def fetch(t, restore=False):
    label = t['slug'] + ' / ' + t['wav']
    first, last = t['byte0'], t['byte1']
    size = last-first+1
    require(re.fullmatch(r'https://archive\.org/download/[\w.\-]+/[\w.\-]+\.wav', t['url'])
            and 0 <= first and 0 < size < 25_000_000, 'Unexpected source or size '+label)
    req = urllib.request.Request(t['url'], headers={
        'Range': f'bytes={first}-{last}', 'Accept-Encoding': 'identity',
        'User-Agent': 'Apollo-loop-receipt-verification/1.0'})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as f:
                require(f.status == 206, 'HTTP '+str(f.status)+' '+label)
                content = f.info()['Content-Range']
                require(content == f"bytes {first}-{last}/{t['total']}", 'Unexpected Content-Range '+str(content))
                data = f.read(size+1)
                require(len(data) == size, 'Short or long read '+label)
                require(sha(data) == t['pcm_sha256'], 'NASA PCM digest differs '+label)
            break
        except Exception:
            if attempt == 2:
                raise
            time.sleep(2**attempt)
    if restore:
        save_original(t, data)
    return dict(scene=t['slug'], slot=t['slot'], http=206, content_range=content, pcm_sha256=sha(data),
                size=size, checked_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--remote', action='store_true', help='Compare fresh Internet Archive byte ranges')
    parser.add_argument('--scene', help='Excerpt name, for example gone')
    parser.add_argument('--restore-raw', action='store_true', help='Fetch and save original PCM as verified WAV cuts')
    args = parser.parse_args()
    scenes = json.loads((ROOT / 'evidence' / 'receipts.json').read_text('utf-8'))
    if args.scene:
        scenes = [s for s in scenes if s['slug'] == args.scene]
    if not scenes:
        parser.error('No matching scene')
    tracks = [t for s in scenes for t in s['tracks']]
    for s in scenes:
        local(ROOT, ROOT/'clips'/s['slug'], s, allow_absent=args.restore_raw)
    if args.remote or args.restore_raw:
        passed = 0
        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs = [(t, pool.submit(fetch, t, args.restore_raw)) for t in tracks]
            for t, job in jobs:
                try:
                    result = job.result()
                    passed += 1
                    print('MATCH', result['scene'], t['wav'], result['content_range'], flush=True)
                except Exception as exc:
                    print('FAILED', t['wav'], str(exc), file=sys.stderr)
        print('Remote PCM verified for', passed, 'of', len(tracks), 'clips.')
        if passed != len(tracks):
            return 1
        if args.restore_raw:
            for s in scenes:
                require(all((ROOT/'clips'/s['slug']/t['raw']).is_file() for t in s['tracks']), 'Missing WAV')
                local(ROOT, ROOT/'clips'/s['slug'], s)
            print('Original WAV cuts verified on disk:', passed)
    print('Local audio verified for', len(scenes), 'excerpts,', len(tracks), 'cleaned feeds and',
          sum(len(s['mixes']) for s in scenes), 'stereo definitions.')
    if not args.scene:
        check_manifest()
    return 0


if __name__ == '__main__':
    sys.exit(main())
