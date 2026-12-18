#!/usr/bin/env python3
"""Download two checked 55-second NASA source ranges and build an Apollo 11 film project."""
from argparse import ArgumentParser
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import urllib.request
import wave
from clip import cut

ROOT = Path(__file__).resolve().parent


def fetch(item, out):
    first, last = item['first'], item['last']
    expected = last - first + 1
    if not (re.fullmatch(r'https://archive\.org/download/[\w.-]+/[\w.-]+\.wav', item['url'])
            and item['ch'] in (1,22) and expected == 55*44100*2):
        raise ValueError('Unexpected demonstration input')
    req = urllib.request.Request(item['url'], headers={'Range':f'bytes={first}-{last}', 'Accept-Encoding':'identity'})
    with urllib.request.urlopen(req,timeout=60) as response:
        if response.status != 206 or response.info()['Content-Range'] != f"bytes {first}-{last}/{item['total']}":
            raise ValueError('Server did not return the requested interval')
        data = response.read(expected+1)
    if len(data) != expected or hashlib.sha256(data).hexdigest() != item['sha256']:
        raise ValueError('Original PCM failed verification')
    with (out / f"ch{item['ch']}.wav").open('xb') as f, wave.open(f,'wb') as w:
        w.setparams((1,2,44100,0,'NONE','not compressed'))
        w.writeframes(data)


def demo(out):
    sources = json.loads((ROOT/'examples/t884.json').read_text())
    out.mkdir(parents=True,exist_ok=False)
    for item in sources:
        fetch(item,out)
    (out/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    def tape(*args):
        subprocess.run([sys.executable,'-B',str(ROOT/'apollo_tape.py'),*args],check=True,cwd=out)
    tape('clock','ch1.wav','--launch','1969-07-16T13:32:00Z','--start','0','--duration','55',
         '--source-url',sources[0]['url'],'--out','clock.json')
    # The measured head/track correction applies to this specific voice track only.
    tape('align','clock.json','--get','102:45:48','--duration','11','--track','ch22.wav','-0.03954','voice.wav')
    stories = json.loads((ROOT/'src/stories.json').read_text(encoding='utf-8'))
    scene=next(s for story in stories for s in story['scenes'] if s['slug']=='longlanding')
    cues=[dict(start=round(c['a']-48,3),end=round(c['b']-48,3),text=c['w'])
          for c in scene['cues'] if c['s']==22 and 48 <= c['a'] < 59]
    (out/'words.json').write_text(json.dumps(cues,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    cut(out/'voice.wav',out/'words.json',3.4,9.4,out/'clip',mission=11,photo=ROOT/'film/public/stills/S69-39593.jpg')
    print(f'Created {out}/clip with a WAV, VTT, SRT, source receipt and editable film project.')


if __name__ == '__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=Path('work/landing'))
    args=parser.parse_args()
    try:
        demo(args.out)
    except (OSError,ValueError,subprocess.CalledProcessError) as exc:
        parser.exit(1,f'{exc}\nUse a new --out folder if retrying a partial download.\n')
