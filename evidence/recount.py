#!/usr/bin/env python3
"""Recount the supplied listening ledgers with Python 3. No downloads or speech models."""
from pathlib import Path
from collections import defaultdict, Counter
import csv,json,gzip,math
from decimal import Decimal
E=Path(__file__).resolve().parent
def read(name):
 with (E/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def load(name):return json.loads((E/name).read_text('utf-8'))
def check(a,b,label):
 if a!=b:raise ValueError(f'{label} differs: computed {a}, recorded {b}')
def sec(t):
 h,m,s=map(int,t.split(':'));return h*3600+m*60+s
def union(times):
 total=0
 for arr in times.values():
  last=-math.inf
  for a,b in sorted(arr):
   total+=max(0,b-max(a,last));last=max(last,b)
 return total
def run():
 v=read('coverage.csv');n=load('counts.json');r=load('edition.json')
 seen=set();rows=[];dur={};source={};stop={}
 for a in v:
  key=a['mission'],a['window'],a['screen_file_sha256']
  dup=key in seen;seen.add(key)
  check(dup,bool(a['same_bytes_as_slot']),'screen duplicate')
  check(sec(a['stop_exclusive'])-sec(a['start']),int(a['decoded_seconds']),'screen clock interval')
  dur[a['mission'],a['window']]=int(a['decoded_seconds'])
  source[a['mission'],a['window'],a['slot']]=key
  stop[key]=sec(a['stop_exclusive'])
  if not int(a['all_zero']) and not dup:rows.append(a)
 for group,x in [('nominal',v),('distinct',rows)]:
  check(len(x),n[group]['slots'],group+' rows')
  check(sum(int(a['decoded_seconds']) for a in x),n[group]['seconds'],group+' audio seconds')
  check(sum(Decimal(a['detected_seconds']) for a in x),Decimal(str(n[group]['speech'])),group+' speech seconds')
 jobs=read('asr-windows.csv');times=defaultdict(list)
 for q in jobs:
  a=sec(q['get']);key=source[q['mission'],q['window'],q['slot']]
  times[key].append((a,min(a+int(q['seconds']),stop[key])))
 check(len(jobs),n['complete'],'ASR inputs')
 check(union(times),n['union_seconds'],'ASR union')
 check(sum(int(a['seconds']) for a in jobs),n['input_seconds'],'gross ASR seconds')
 print(f"{len(dur)} windows / {sum(dur.values()):,} mission seconds / {len(v)} channel-window rows")
 print(f"{n['distinct']['seconds']//60:,} distinct nonblank channel-minutes / {n['distinct']['speech']:,} detector seconds")
 print(f"{len(jobs):,} ASR jobs / {union(times):,} distinct input seconds")
 masters=read('native-tracks.csv');orig=r['native']
 check(len(masters),orig['files'],'original recordings')
 check(sum(int(a['seconds']) for a in masters if a['role']!='timecode'),orig['scored_seconds'],'master screening seconds')
 check(sum(int(a['last_byte_inclusive'])+1-int(a['first_byte']) for a in read('native-ranges.csv')),orig['bytes_with_handles'],'retrieved master bytes')
 shared=load('shared-summary.json')['0'];foreground=load('foreground-summary.json')
 check(len(read('native-asr.csv')),shared['complete'],'speech without a strong match')
 check(len(read('foreground-asr.csv')),foreground['jobs'],'residual speech jobs')
 print(f"{len(masters)} original files / {orig['scored_seconds']:,} seconds screened separately. Times overlap.")
 tr=read('transcript.csv');s=load('receipts.json');cuts=read('sources.csv');ranges=read('range-checks.csv')
 check(len(s),r['scenes'],'excerpts');check(len(cuts),r['tracks'],'source cuts')
 check(len(set(a['filename'] for a in cuts)),r['wavs'],'source WAVs')
 check(len(tr),r['cues'],'transcript cues')
 check(len(set(a['rank'] for a in tr)),r['stories'],'findings')
 check(sum(int(a['size']) for a in ranges),r['rawbytes'],'remote PCM bytes')
 check(sum(len(a['mixes']) for a in s),r['mixes'],'stereo comparisons')
 check(Counter(a['pcm_sha256'] for a in ranges),Counter(a['pcm_sha256'] for a in cuts),'remote vs source PCM digests')
 mission=defaultdict(list);tracks=defaultdict(list)
 for a in s:
  t=sec(a['start']);span=(t,t+a['duration'])
  mission[a['tracks'][0]['m']].append(span)
  for ch in a['tracks']:tracks[ch['m'],ch['wav']].append(span)
 check(union(mission),r['unique_clock'],'time shown');check(union(tracks),r['unique_track_seconds'],'track time')
 print(f"{r['stories']} findings / {len(s)} excerpts / {len(tr):,} cues / {len(cuts)} cuts / {r['mixes']} stereo pairs")
 print('Counts agree. Use verify.py for the files and original archive bytes.')
if __name__=='__main__':run()
