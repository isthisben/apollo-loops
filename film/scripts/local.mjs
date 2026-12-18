import {readFile} from 'node:fs/promises'
import {join,resolve} from 'node:path'
import {createHash} from 'node:crypto'
import {validateConfig} from './core.mjs'

// A project uses two fixed local filenames. Metadata can never supply an FFmpeg URL.
export async function localPlan(directory) {
  if(!directory)throw Error('Use --local with a clip.py export directory')
  const home=resolve(directory)
  const {title,mission,get,duration,audioSha256,photoSha256,lines}=JSON.parse(await readFile(join(home,'edit.json'),'utf8'))
  if(!Number.isFinite(get)||get<0||typeof title!=='string'||title.length>24)throw Error('Invalid local clip')
  let last=0
  if(!Array.isArray(lines)||!lines.length)throw Error('Missing local captions')
  for(const [a,b,text] of lines){
    if(!(Number.isFinite(a)&&Number.isFinite(b)&&a>=last&&b>a&&b<=duration&&typeof text==='string'&&text.trim()&&text.split('\n').length<=3))throw Error('Invalid local caption')
    last=b
  }
  for(const [name,sha] of [['audio.wav',audioSha256],['photo.jpg',photoSha256]]){
    const data=await readFile(join(home,name))
    if(createHash('sha256').update(data).digest('hex')!==sha)throw Error('Changed input '+name)
    if(name==='audio.wav'&&(data.toString('ascii',0,4)!=='RIFF'||data.toString('ascii',8,12)!=='WAVE'))throw Error('Expected WAV')
  }
  const input={file:'audio.wav',sha256:audioSha256}
  const c=validateConfig({id:'local',mission,width:1080,height:1280,fps:30,channels:1,context:title,title,duration,
    events:[{mission,scene:'local',feed:'1',from:0,to:duration,at:0,end:duration,get,stereo:false,inputs:[input]}],
    scenes:[{id:'local',start:0,end:duration,reviewAt:duration/2,photo:'local',crop:[.5,.5,1]}],photoSha256,
    posterTime:(lines[0][0]+lines[0][1])/2,lines,readability:lines.map(([from,to,text])=>({from,to,text}))})
  return {c,home,rate:48000,localPhoto:join(home,'photo.jpg')}
}
