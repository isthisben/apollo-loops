#!/usr/bin/env python3
"""Build a self-contained HTML player and readable companions from trusted local inputs.

Run python3 build.py --check for a read-only comparison. Python-Markdown is the
only build dependency. No dependencies or network requests are needed to listen.
"""
import argparse
import html
import json
from pathlib import Path
import re
import markdown

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'src'
EVIDENCE = ROOT / 'evidence'

def read(path):
    return path.read_text(encoding='utf-8')

def load(path):
    return json.loads(read(path))

def render_player():
    stories = load(SRC / 'stories.json')
    receipts = {r['slug']: r for r in load(EVIDENCE / 'receipts.json')}
    seen = set()
    for block in stories:
        for scene in block['scenes']:
            key = scene['slug']
            source = receipts[key]
            if key in seen or source['start'] != scene['get'] or source['duration'] != scene['d']:
                raise ValueError(f'Check scene timing and unique names for {key}')
            seen.add(key)
            scene['tracks'] = source['tracks']
            scene['mixes'] = source['mixes']
            slots = {t['slot'] for t in source['tracks']}
            for cue in scene['cues']:
                if cue['s'] not in slots or not 0 <= cue['a'] < cue['b'] <= scene['d'] + .01:
                    raise ValueError(f'Check transcript cue for {key}, {cue}')
    if seen != set(receipts):
        raise ValueError('The recording manifest and the player differ')
    data = dict(totals=load(EVIDENCE / 'edition.json'), stories=stories)
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    return (read(SRC / 'template.html').replace('/*CSS*/', read(SRC / 'style.css'))
            .replace('/*DATA*/', payload).replace('/*PLAYER*/', read(SRC / 'player.js')))

def render_reader(source):
    text = read(source)
    body = markdown.markdown(text, extensions=['tables','fenced_code'])
    body = re.sub(r'href="((?:\.\./)?(?:evidence/)?(?:FINDINGS|METHODS|CROSSCHECKS))\.md([#"])',
                  r'href="\1.html\2', body)
    body = body.replace('<table>', '<div class="scroll"><table>').replace('</table>', '</table></div>')
    body = re.sub(r'<table>(?=\s*<thead>\s*<tr>\s*<th[^>]*>GET ≈)', '<table class="transcript">', body)
    mark = '../' if source.parent == EVIDENCE else ''
    title = html.escape(text.splitlines()[0].lstrip('# '))
    quick = ('<script>'+read(SRC / 'reader.js')+'</script>') if source.name=='FINDINGS.md' else ''
    nav = '<a href="'+mark+'FINDINGS.html">Ten to hear first</a>' if not quick else ''
    meta = '<meta name="viewport" content="width=device-width, initial-scale=1">'
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">{meta}
<meta name="referrer" content="no-referrer">
<title>{title} · Apollo 11 and 13</title>
<style>{read(SRC/'reader.css')}</style>
</head><body id="top">
<nav><a href="{mark}index.html">← Open the recordings</a>{nav}<a href="{source.name}" download>Download Markdown</a></nav>
<main>{body}</main>
<footer><a href="#top">Back to top</a><a href="{mark}index.html">Open the recordings</a></footer>
{quick}</body></html>"""

def build(check=False):
    pages = {ROOT / 'index.html': render_player()}
    for doc in (ROOT / 'FINDINGS.md', EVIDENCE / 'CROSSCHECKS.md', EVIDENCE / 'METHODS.md'):
        pages[doc.with_suffix('.html')] = render_reader(doc)
    for path, content in pages.items():
        encoded = (content.rstrip()+'\n').encode('utf-8')
        if check:
            if path.read_bytes() != encoded:
                raise ValueError(f'Stale page: {path.name}')
        else:
            path.write_bytes(encoded)
    print(('Checked' if check else 'Built'),len(pages),'static pages')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Compare outputs without writing')
    build(parser.parse_args().check)
