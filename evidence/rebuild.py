#!/usr/bin/env python3
"""Regenerate the listening copies locally from the raw cuts and the supplied time map.
Python 3 with numpy, scipy and an FFmpeg build containing libmp3lame.
No network access. Outputs are temporary unless --to names a new directory.
The original encoder build determines byte-for-byte matches. A difference on another
system need not indicate a change in content. Use verify.py for source integrity.
"""
from pathlib import Path
import json, csv, wave, hashlib, subprocess, argparse, tempfile, shutil
import numpy as np
from scipy import linalg, ndimage, signal
from scipy.interpolate import PchipInterpolator
E=Path(__file__).resolve().parent
R=16000
def sha(data):
 return hashlib.sha256(data).hexdigest()

def band(y,r=8000,lo=210,hi=3350):
 return signal.sosfiltfilt(signal.butter(4,[lo,hi],fs=r,btype='bandpass',output='sos'),y).astype(np.float32)

def clocked(y,r,coords,hz=6400):
 x=signal.sosfiltfilt(signal.butter(8,hz,btype='lowpass',fs=r,output='sos'),y.astype('float32')/32768)
 return np.interp(coords,np.arange(len(y)),x).astype('float32')

def reduce_noise(y,r=R,amount=1.65,floor=.22,high=3900,low=158):
 # 40 ms frames, 75% overlap. Estimate the steady bed across the clip.
 x=band(y,r,low,high)
 n=round(.04*r)
 hop=n//4
 f,t,z=signal.stft(x,r,nperseg=n,noverlap=n-hop)
 p=abs(z).astype('float64')**2
 base=np.quantile(p,.16,axis=1,keepdims=True)
 ps=ndimage.gaussian_filter(p,(.60,1.30))
 # Smooth, bounded spectral subtraction. Dampen persistent narrow tones separately.
 local=ndimage.median_filter(base,(9,1))
 excess=np.maximum(0,(base+1.e-12)/(local+1.e-12)-4.)
 mask=np.sqrt(np.clip(1.-(amount+np.minimum(excess*.28,4))*base/(ps+1e-14),floor**2,1.))
 mask*=np.maximum(.16,1./(1.+.09*excess))**.45
 m=ndimage.gaussian_filter(mask,(.51,1.12))
 _,a=signal.istft(z*m,r,nperseg=n,noverlap=n-hop)
 return a[:len(y)].astype('float32')

def rms(y):return float(np.sqrt(np.mean(np.asarray(y,dtype='float64')**2)))

def present(y,r=R,target_db=-18,max_gain=14):
 # Slow variable gain on voices, stop increasing gain during pauses and dropouts.
 e=np.sqrt(np.maximum(0,ndimage.uniform_filter1d(y.astype(float)**2,round(r*.19))))
 e=ndimage.maximum_filter1d(e,round(.33*r))
 env=ndimage.uniform_filter1d(e,round(.34*r))
 hi=max(float(np.quantile(env,.83)),.003)
 rel=np.clip((hi/np.maximum(env,.002))**.45,.52,1.86)
 x=y*rel
 level=max(rms(x),.76*np.quantile(env*rel,.75),.0001)
 gain=min(10**(target_db/20)/level,max_gain)
 x=x*gain
 # Soft knee only above a safe peak for MP3. Linear at ordinary levels.
 au=np.abs(x)
 x=np.where(au>.61,np.sign(x)*(.61+.26*np.tanh((au-.61)/.26)),x)
 return x.astype('float32')

def enhance(y,m):
 return present(reduce_noise(y,amount=2.65 if m==11 else 2.15,floor=.18 if m==11 else .26,high=3700 if m==11 else 3910,low=166 if m==11 else 147))

def residual(x,b,base=(2,21655),d=.155,half=13):
 # Fit a two-path channel using tapered, regularized windows.
 L=int(d*R);n=4*L
 S=max(abs(t) for t in base)+half
 y=np.pad(b,(S,S+L))
 frames=np.lib.stride_tricks.sliding_window_view(y,2*half+1)
 zz=np.column_stack([frames[S+t-half:S+t-half+len(b)] for t in base])
 w=signal.windows.hann(n,sym=False).astype('float32')
 out=np.zeros_like(x);win=np.zeros_like(x)
 for i in range(-2*L,len(x)-L,L):
  a=max(0,i);c=min(len(x),i+n)
  z=zz[a:c];u=x[a:c];v=w[a-i:c-i]
  weight=v.copy()
  for j in range(3):
   X=z*weight[:,None];A=X.T@z;B=X.T@u
   damp=.001*np.trace(A)/A.shape[0]+1e-8
   A+=np.eye(A.shape[0])*damp
   p=linalg.solve(A,B,assume_a='pos',check_finite=False)
   res=u-z@p
   weight=v*np.minimum(1,np.maximum(.001,1.3*np.median(np.abs(res)))/(np.abs(res)+1e-7))
  out[a:c]+=v*res;win[a:c]+=v
 return out/np.maximum(win,1e-10)

def st(y,sr=R,n=640,hp=128):
 return signal.stft(y,sr,nperseg=n,noverlap=n-hp)[-1]

def ist(z,length,sr=R,n=640,hp=128):
 return signal.istft(z,sr,nperseg=n,noverlap=n-hp)[-1][:length]

def avg(a,k=(.66,1.63)):
 return ndimage.gaussian_filter(a,k)

def notch(x,b,floor=.11):
 """b is a diagnostic residual from a two-path channel estimate recomputed on raw audio."""
 u=st(x)
 r=st(b)
 p=avg(abs(u)**2)
 m=avg(abs(r)**2)
 mask=avg(np.clip((m/(p+1.e-12))**.61,floor,1.),(.6,1.17))
 assert mask.max()<=1.00001
 return ist(u*mask,len(x)),mask

def deecho(x,delay=1.35325,strength=1.4,floor=.10,smooth=(1.34,4.0)):
 """Attenuate leading bins coherent with their own copy 1.353 s later. Keep original phase."""
 i=round(delay*R)
 right=np.pad(x[i:],(0,i))
 y,z=st(x),st(right)
 p=avg(abs(y)**2,smooth)
 q=avg(abs(z)**2,smooth)
 co=abs(avg(y*z.conj(),smooth))**2/(1.e-15+p*q)
 assert np.max(co)<=1.0001
 w=np.maximum(floor,(1-np.clip(co,0,1.))**strength)
 mask=avg(w,(.58,1.4))
 return ist(y*mask,len(x)),mask

# Measured telephone sides have dissimilar levels. Times are relative to the excerpt.
# Interpolate in dB. The envelope multiplies the whole feed, never a separated voice.
ramps={
 ('whitehouse',52): [(7.52,11.44,7),(22.91,25.25,5),(27.39,30.23,3),(32.5,32.85,4)],
 ('briefing',52):[(3.76,4.27,5),(6.34,6.65,11),(7.7,8.52,13),(28.79,30.40,8),(32.04,32.42,12)],
 ('costing',52):[(26.32,26.83,10),(37.84,41.45,9),(53.72,59,9),(59.9,62,9)],
 ('arithmetic',52):[(27.38,30.66,10),(42.32,46.01,9),(50.73,51.58,8)],
}
def telephone(x,slug,c,r=R):
 curve=ramps.get((slug,c),[])
 if not curve:return x
 t=np.arange(len(x))/r
 db=np.zeros(len(t))
 for a,b,v in curve:
  fraction=np.minimum(np.clip((t-a+.065)/.065,0,1),np.clip((b+.055-t)/.055,0,1))
  db=np.maximum(db,v*(1-np.cos(fraction*np.pi))/2)
 amplified=x*np.power(10,db/20)
 au=np.abs(amplified)
 return np.where((au>.61)&(db>.001),np.sign(amplified)*(.61+.26*np.tanh((au-.61)/.26)),amplified).astype('float32')

def encode(a,target,per_channel=64):
 assert len(a)>16000 and np.isfinite(a).all() and np.max(np.abs(a))<=1.0
 channels=a.shape[1] if a.ndim==2 else 1
 b=a.astype('<f4').tobytes()
 cmd=[str(ffmpeg),'-nostdin','-v','error','-y','-threads','1','-f','f32le','-ar','16000','-ac',str(channels),'-i','pipe:0','-c:a','libmp3lame','-b:a',str(per_channel*channels)+'k','-map_metadata','-1','-write_xing','1','-id3v2_version','3',str(target)]
 subprocess.run(cmd,input=b,check=True)

def original(p,t,knots):
 if not p.resolve().is_relative_to(E.parent/'clips'):raise ValueError(p)
 with wave.open(str(p),'rb') as f:
  x=np.frombuffer(f.readframes(f.getnframes()),'<i2')
 if sha(x.tobytes())!=t['pcm_sha256']:raise ValueError('raw PCM mismatch '+str(p))
 if t['m']==13:return x.astype('float32')/32768.
 d=t['duration']
 y=knots[t['slug']+'-'+str(t['slot'])]
 assert np.max(abs(np.array(y)-t['wav_positions']))<.000005
 f=PchipInterpolator(np.arange(d+1),y)
 return clocked(x,t['sr'],f(np.arange(16000*d)/16000)*t['sr']-t['i0'])

def process(k,m,c,feeds,how):
 z=feeds[c]
 if how in ('overlap','echo'):
  z=band(z,R,140,3870)
  if how=='echo':z,_=deecho(z,strength=3)
  else:
   masks=[]
   for ref in (50,14):
    b=band(feeds[ref],R,140,3870)
    rr=residual(z,b,d=.13,half=12)
    masks.append(notch(z,rr)[1])
   z=ist(st(z)*np.minimum.reduce(masks),len(z))
 return telephone(enhance(z,m),k,c)

def test(tgt,scenes):
 info={(t['scene'],int(t['slot'])):t for t in csv.DictReader(open(E/'treatment.csv',encoding='utf8'))}
 knots=json.loads((E/'timemap.json').read_text())
 failures=0;counts=[0,0,0,0]
 def check(i,label,data,digest):
  nonlocal failures
  counts[i]+=1
  if sha(data)!=digest:
   failures+=1
   print('DIFFERENT',k,label,flush=True)
 for s in scenes:
  k=s['slug'];folder=E.parent/'clips'/k
  paths=[t[a] for t in s['tracks'] for a in ('raw','clean')]+[g['file'] for g in s['mixes'] if 'file' in g]
  if any(Path(n).name!=n or '..' in n for n in [k]+paths):raise ValueError(k)
  d=tgt/k;d.mkdir()
  if any(not (folder/t['raw']).exists() for t in s['tracks']):
   raise SystemExit('Missing original WAV. First run python3 evidence/verify.py --restore-raw --scene '+k)
  src={t['slot']:original(folder/t['raw'],t,knots) for t in s['tracks']}
  stems={}
  for t in s['tracks']:
   c=t['slot'];r=info[k,c]
   check(0,str(c)+' aligned',src[c].astype('<f4').tobytes(),r['aligned_pcm_f32le'])
   y=process(k,t['m'],c,src,r['method']);stems[c]=y
   check(1,str(c)+' restored',y.astype('<f4').tobytes(),r['clean_pcm_f32le'])
   fn=d/t['clean'];encode(y,fn,t['kbps']);check(2,fn.name,fn.read_bytes(),t['clean_sha256'])
  for g in s['mixes']:
   if 'file' not in g: continue
   fn=d/g['file']
   encode(np.column_stack([stems[g['left']],stems[g['right']]]),fn,g['kbps_per_channel'])
   check(3,fn.name,fn.read_bytes(),g['mix_sha256'])
 print(len(scenes),'excerpts. Checks for aligned PCM, restored PCM, single MP3, featured stereo MP3',counts,'differences',failures,flush=True)
 return int(failures!=0)

def main():
 global ffmpeg
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--ffmpeg',default='ffmpeg');p.add_argument('--scene');p.add_argument('--to',type=Path)
 opts=p.parse_args()
 ffmpeg=shutil.which(opts.ffmpeg)
 if not ffmpeg:p.error('FFmpeg with libmp3lame is required.')
 clips=[s for s in json.loads((E/'receipts.json').read_text()) if not opts.scene or opts.scene==s['slug']]
 if not clips:p.error('Unknown scene.')
 if opts.to:
  opts.to.mkdir(parents=True,exist_ok=False)
  return test(opts.to,clips)
 with tempfile.TemporaryDirectory() as temp:return test(Path(temp),clips)

if __name__=='__main__':raise SystemExit(main())
