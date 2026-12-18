#!/usr/bin/env python3
"""Search the selected Apollo cues and cut local, clock-aligned editing assets."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import unicodedata

ROOT = Path(__file__).resolve().parent


def get_seconds(value):
    """Parse mission elapsed time, HHH:MM:SS[.sss], to seconds."""
    try:
        h, m, s = value.split(':')
        if not (int(h) >= 0 and 0 <= int(m) < 60 and 0 <= float(s) < 60):
            raise ValueError
        return int(h) * 3600 + int(m) * 60 + float(s)
    except ValueError:
        raise ValueError('GET must be HHH:MM:SS[.sss]') from None


def stamp(sec, separator='.', *, mission=False):
    h, rem = divmod(round(sec * 1000), 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f'{h:0{3 if mission else 2}d}:{m:02d}:{s:02d}{separator}{ms:03d}'


def normalized(value):
    return ' '.join(unicodedata.normalize('NFKC', value).casefold().replace('’', "'").split())


class Collection:
    def __init__(self, root=ROOT):
        self.root = Path(root)
        self.receipts = {s['slug']: s for s in json.loads((self.root / 'evidence/receipts.json').read_text())}
        self.scenes = {s['slug']: (story, s) for story in json.loads((self.root / 'src/stories.json').read_text())
                       for s in story['scenes']}

    def search(self, phrase='', mission=None, channel=None, since=None, until=None):
        """Yield cue records matching all supplied filters; GET ranges overlap cues."""
        start = get_seconds(since) if since else 0
        end = get_seconds(until) if until else float('inf')
        if end <= start:
            raise ValueError('GET range must have positive duration')
        for slug, (story, scene) in self.scenes.items():
            if mission is not None and mission != scene['mission']:
                continue
            base = get_seconds(scene['get'])
            feeds = {t['slot']: t for t in self.receipts[slug]['tracks']}
            for cue in scene['cues']:
                track = feeds[cue['s']]
                if channel is not None:
                    key = normalized(str(channel))
                    if (int(key) != cue['s'] if key.isdecimal() else key not in normalized(track['display'])):
                        continue
                if normalized(phrase) not in normalized(cue['w']) or base + cue['b'] <= start or base + cue['a'] >= end:
                    continue
                yield {'scene': slug, 'story': story['title'], 'mission': scene['mission'],
                       'channel': cue['s'], 'feed': track['display'], 'quote': cue['w'],
                       'start': cue['a'], 'end': cue['b'], 'get_start': stamp(base + cue['a'], mission=True),
                       'get_end': stamp(base + cue['b'], mission=True), 'player': f'index.html#{slug}/{cue["s"]}/{cue["a"]}',
                       'source': track['source_time_url']}

    def export(self, scene, channel, start, end, destination):
        """Cut a mono feed or published mix (e.g. mix-16-19); interval is scene seconds."""
        if scene not in self.scenes:
            raise ValueError(f'Unknown scene: {scene}')
        story, data = self.scenes[scene]
        receipt = self.receipts[scene]
        if not 0 <= start < end <= data['d']:
            raise ValueError(f'Interval must satisfy 0 <= start < end <= {data["d"]}')
        tracks = {t['slot']: t for t in receipt['tracks']}
        channel = str(channel)
        if channel.isdecimal():
            channel = str(int(channel))
        mix = next((m for m in receipt['mixes'] if channel == f'mix-{m["left"]}-{m["right"]}'), None)
        if mix:
            slots = [mix['left'], mix['right']]
            ears = ['L', 'R']
        elif channel.isdigit() and int(channel) in tracks:
            slots = [int(channel)]
            ears = ['mono']
        else:
            raise ValueError('Choose an available channel or published mix from the scene')
        inputs = [(mix['file'], mix['mix_sha256'])] if mix and mix.get('file') else [
            (tracks[i]['clean'], tracks[i]['clean_sha256']) for i in slots]
        flags, sources = [], []
        for filename, expected_hash in inputs:
            source = self.root / 'clips' / scene / filename
            if hashlib.sha256(source.read_bytes()).hexdigest() != expected_hash:
                raise ValueError(f'Clip hash differs from receipt: {source}')
            flags += ['-i', str(source)]
            sources.append({'file': str(source.relative_to(self.root)), 'sha256': expected_hash,
                            'type': 'clock-corrected MP3 preview'})
        if len(inputs) == 2:
            flags += ['-filter_complex', '[0:a][1:a]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR']
        ffmpeg = shutil.which('ffmpeg')
        if not ffmpeg:
            raise ValueError('ffmpeg must be available on PATH')
        dest = Path(destination)
        dest.mkdir()
        base = get_seconds(data['get'])
        cues = []
        labels = {slot: f'{ear} {slot} · {tracks[slot]["display"]}' for ear, slot in zip(ears, slots)}
        for c in sorted(data['cues'], key=lambda cue: cue['a']):
            if c['s'] in slots and c['a'] < end and c['b'] > start:
                cues.append({'channel': c['s'], 'label': labels[c['s']], 'quote': c['w'],
                             'scene_start': c['a'], 'scene_end': c['b'],
                             'start': round(max(c['a'], start) - start, 6),
                             'end': round(min(c['b'], end) - start, 6),
                             'clipped': c['a'] < start or c['b'] > end})
        metadata = {'mission': data['mission'], 'story': story['title'], 'scene': scene,
                    'scene_get': data['get'], 'start_seconds': start, 'end_seconds': end,
                    'get_start': stamp(base + start, mission=True), 'get_end': stamp(base + end, mission=True),
                    'player': f'index.html#{scene}/{channel}/{start}',
                    'input': sources[0] if len(sources) == 1 else {'files': sources},
                    'output': 'audio.wav',
                    'tracks': [source_info(tracks[slot], ear, start, end, data['d']) for ear, slot in zip(ears, slots)],
                    'story_sources': story['sources'], 'cues': cues,
                    'notes': ['WAV is decoded from the lossy local preview, not original archive PCM.',
                              'GET, cue boundaries and selected archive offsets are approximate.',
                              'Clipped cues preserve the complete annotated quote; the audio may contain only part of it.',
                              'Feed labels identify recorder circuits, not individual speakers. Other voices may be present.']}
        try:
            subprocess.run([ffmpeg, '-nostdin', '-v', 'error', *flags, '-ss', str(start),
                            '-t', str(end - start), '-c:a', 'pcm_s16le', str(dest / 'audio.wav')], check=True)
            (dest / 'subtitles.vtt').write_text('WEBVTT\n\n' + subtitle_text(cues, vtt=True), encoding='utf-8')
            for slot in slots:
                (dest / f'channel-{slot}.srt').write_text(subtitle_text([c for c in cues if c['channel'] == slot]), encoding='utf-8')
            (dest / 'provenance.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        except Exception:
            shutil.rmtree(dest)
            raise
        return metadata


def archive_position(track, pos, duration):
    """Map corrected scene time to the archive WAV axis, as in the web player."""
    y = track['wav_positions']
    if len(y) == 2:
        return (track['i0'] + pos * (track['i1'] - track['i0']) / duration) / track['sr']
    i = min(duration - 1, int(pos))
    return y[i] + (y[i + 1] - y[i]) * (pos - i)


def source_info(track, ear, start, end, duration):
    a, b = [archive_position(track, t, duration) for t in (start, end)]
    return {'ear': ear, 'channel': track['slot'], 'feed': track['display'], 'tape_channel': track['tape_channel'],
            'archive_item': track['archive'], 'archive_wav': track['url'], 'scene_source_url': track['source_time_url'],
            'mission_player': track['play'], 'selected_wav_seconds_est': [a, b],
            'selected_source_url_est': f'{track["url"]}#t={a:.6f},{b:.6f}',
            'whole_scene_receipt': {k: track[k] for k in ('wav', 'sr', 'i0', 'i1', 'byte0', 'byte1', 'pcm_sha256', 'wav_positions')}}


def subtitle_text(cues, vtt=False):
    separator = '.' if vtt else ','
    return ''.join(f'{i}\n{stamp(c["start"], separator)} --> {stamp(c["end"], separator)}\n'
                   f'[{c["label"]}] {c["quote"]}\n\n' for i, c in enumerate(cues, 1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    search = commands.add_parser('search', help='Search curated transcript cues')
    search.add_argument('phrase', nargs='?', default='')
    search.add_argument('--mission', type=int, choices=[11, 13])
    search.add_argument('--channel', help='Recorder slot or part of feed label')
    search.add_argument('--since', help='Starting GET, HHH:MM:SS')
    search.add_argument('--until', help='Ending GET, HHH:MM:SS')
    search.add_argument('--json', action='store_true')
    export = commands.add_parser('export', help='Export local audio, subtitles and provenance')
    export.add_argument('scene')
    export.add_argument('channel', help='Recorder slot or mix-L-R, e.g. mix-16-19')
    export.add_argument('--start', type=float, required=True, help='Scene offset in seconds')
    export.add_argument('--end', type=float, required=True, help='Scene offset in seconds')
    export.add_argument('--to', required=True, help='New output directory')
    args = parser.parse_args()
    try:
        collection = Collection()
        if args.command == 'search':
            results = list(collection.search(args.phrase, args.mission, args.channel, args.since, args.until))
            if args.json:
                print(json.dumps(results, ensure_ascii=False, indent=2))
            else:
                for r in results:
                    print(f'Apollo {r["mission"]} {r["get_start"]} · {r["scene"]} {r["start"]:.2f}–{r["end"]:.2f}s · {r["channel"]} {r["feed"]}\n  {r["quote"]}\n  {r["player"]}')
        else:
            collection.export(args.scene, args.channel, args.start, args.end, args.to)
            print(f'Exported to {args.to}')
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
