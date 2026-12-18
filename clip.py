#!/usr/bin/env python3
"""Find words in a timed transcript, then cut a mono WAV, captions and a film project."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import textwrap
import wave
from loops import normalized, stamp, subtitle_text, get_seconds


def segments(source):
    """Read Whisper JSON or a list of {start, end, text} in seconds from WAV zero."""
    rows = json.loads(Path(source).read_text(encoding="utf-8"))
    if isinstance(rows, dict):
        rows = rows["segments"]
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty list of timed segments")
    previous = 0
    for row in rows:
        a, b = float(row["start"]), float(row["end"])
        text = " ".join(row["text"].split())
        if not (previous <= a < b < float("inf") and text):
            raise ValueError(f"Check segment at {a} for invalid timing, overlap or empty text")
        previous = b
        yield a, b, text


def cut(source, transcript, start, end, out, *, mission, photo=None, get=None, label="Mission Control"):
    """Read only the selected audio frames. All output paths live under a fresh directory."""
    source, out = Path(source), Path(out)
    if not 1 <= mission <= 17 or not 0 <= start < end:
        raise ValueError("Invalid mission or cut")
    receipt = source.with_suffix(source.suffix + ".json")
    parent = None
    if receipt.is_file():
        record = json.loads(receipt.read_text())
        if record.get('format') == 'apollo-tape-render-v1':
            with source.open('rb') as f:
                h = sha256()
                for block in iter(lambda: f.read(1024*1024), b''):
                    h.update(block)
            if h.hexdigest() != record['output_sha256']:
                raise ValueError("Source WAV no longer matches the synchronization receipt")
            parent = {k: record[k] for k in ('get_start','offset_tape_seconds','clock_sha256','output_sha256')}
            parent['voice_pcm_sha256'] = record['voice_source']['pcm_sha256']
            if get is None:
                get = record['get_start']
            if abs(get-record['get_start']) > .001:
                raise ValueError("GET conflicts with the synchronization receipt")
    if get is None or not 0 <= get < 1000*3600:
        raise ValueError("Supply the GET of WAV zero with --get HHH:MM:SS")
    duration = end-start
    if not 4 <= duration <= 90 or abs(duration*30-round(duration*30)) > .00001:
        raise ValueError("Select 4–90 seconds ending on a whole video frame (30 fps)")
    duration = round(duration*30)/30
    end = start+duration
    with wave.open(str(source), "rb") as wav:
        rate = wav.getframerate()
        if wav.getnchannels()!=1 or wav.getsampwidth()!=2 or not 4000 <= rate <= 48000:
            raise ValueError("Use a synchronized mono 16-bit PCM WAV (4–48 kHz)")
        first, stop = round(start*rate), round(end*rate)
        if stop > wav.getnframes():
            raise ValueError("Cut extends beyond source WAV")
        wav.setpos(first)
        data = wav.readframes(stop-first)
        if len(data) != 2*(stop-first):
            raise ValueError("Truncated WAV")
    cues, lines = [], []
    for a,b,words in segments(transcript):
        if b <= start or a >= end:
            continue
        x,y = round(max(a-start,0),6),min(round(b-start,6),duration)
        if x>=y:
            raise ValueError("Sub-microsecond cue fragment at cut boundary")
        cues.append(dict(start=x,end=y,quote=words,label=label,clipped=a<start or b>end))
        wrapped=textwrap.wrap(words,29,break_long_words=False,break_on_hyphens=False)
        if photo and (len(wrapped)>3 or any(len(line)>35 for line in wrapped)):
            raise ValueError(f"Split long captions into shorter timed phrases near {a}s")
        lines.append([x,y,"\n".join(wrapped)])
    if not cues:
        raise ValueError("No matching transcript segments in this cut")
    image = Path(photo).read_bytes() if photo else None
    if image is not None and not image.startswith(b'\xff\xd8\xff'):
        raise ValueError("Use a JPEG photograph")
    out.mkdir(parents=True,exist_ok=False)
    try:
        with wave.open(str(out/"audio.wav"),"wb") as w:
            w.setparams((1,2,rate,0,'NONE','not compressed'))
            w.writeframes(data)
        (out/'subtitles.vtt').write_text('WEBVTT\n\n'+subtitle_text(cues,True),encoding='utf-8')
        (out/'subtitles.srt').write_text(subtitle_text(cues),encoding='utf-8')
        def write(name,obj):
            (out/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        digest=sha256((out/"audio.wav").read_bytes()).hexdigest()
        write('provenance.json',dict(mission=mission,source=source.name,source_interval=[first,stop],
            sample_rate=rate,interval_pcm_sha256=sha256(data).hexdigest(),output_sha256=digest,
            get_start=stamp(get+start,mission=True),alignment=parent,transcript_sha256=sha256(Path(transcript).read_bytes()).hexdigest(),
            photo_name=Path(photo).name if photo else None,cues=cues))
        if image is not None:
            (out/'photo.jpg').write_bytes(image)
            write('edit.json',dict(title=label,mission=mission,get=get+start,duration=duration,
                                   audioSha256=digest,photoSha256=sha256(image).hexdigest(),lines=lines))
    except Exception:
        shutil.rmtree(out)
        raise
    return cues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='operation',required=True)
    find=sub.add_parser('search')
    find.add_argument('transcript',type=Path)
    find.add_argument('phrase')
    export=sub.add_parser('export')
    export.add_argument('source',type=Path)
    export.add_argument('transcript',type=Path)
    export.add_argument('--mission',type=int,required=True)
    export.add_argument('--get',type=get_seconds,help='GET at WAV zero, read by default from the tape receipt')
    export.add_argument('--start',type=float,required=True)
    export.add_argument('--end',type=float,required=True)
    export.add_argument('--out',type=Path,required=True)
    export.add_argument('--photo',type=Path,help='Include a local JPEG to create a renderable project')
    args=parser.parse_args()
    try:
        if args.operation=='search':
            for a,b,text in segments(args.transcript):
                if normalized(args.phrase) in normalized(text):
                    print(f'{a:.3f}–{b:.3f}  {text}')
        else:
            cues=cut(args.source,args.transcript,args.start,args.end,args.out,mission=args.mission,photo=args.photo,get=args.get)
            print(f'{len(cues)} captions in {args.out}')
            if any(c['clipped'] for c in cues):
                print("A boundary clips a quote. Review the cut before sharing.")
    except (ValueError, KeyError, TypeError, OSError, AttributeError, EOFError, wave.Error) as exc:
        parser.exit(2,f'error: {exc}\n')


if __name__ == '__main__':
    main()
