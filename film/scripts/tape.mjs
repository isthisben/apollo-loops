import {readFile,writeFile} from 'node:fs/promises'
import {createHash} from 'node:crypto'
import {spawnSync} from 'node:child_process'
import {join,resolve} from 'node:path'
import {binary,root,run,validateConfig} from './core.mjs'
const rate=48000
const digest=data=>createHash('sha256').update(data).digest('hex')
const clock=get=>get.split(':').reduce((n,k)=>n*60+Number(k),0)
const round=t=>Math.round(t*100000)/100000
const stamp=n=>new Date(Math.round(n*1000)).toISOString().slice(11,23)
export async function plan(id='liftoff') {
  if (!/^[a-z][a-z0-9-]*$/.test(id)) throw Error('Use a lowercase film name, e.g. liftoff')
  const name=(id==='liftoff'?'film':id)+'.config.json'
  const c=validateConfig(JSON.parse(await readFile(join(root,name),'utf8')))
  if(c.id!==id)throw Error('Set the film id to '+id)
  if(c.width!==1080||c.height!==1280||c.fps!==30)throw Error('This layout requires 1080 × 1280 at 30 fps')
  const home=resolve(process.env.AUDIO_ROOT||join(root,'..'))
  const receipts=JSON.parse(await readFile(join(home,'evidence/receipts.json'),'utf8'))
  if(c.events.some(e=>e.scene==='odyssey')) {
    const reply=JSON.parse(await readFile(join(root,'public/return/odyssey.json'),'utf8'))
    receipts.push({...reply,tracks:[reply],mixes:[]})
  }
  let cursor=0
  for(const e of c.events){
    const row=receipts.find(r=>r.slug===e.scene)
    if(!row||e.from<0||!(e.to>e.from)||e.to>row.duration)throw Error('Invalid source cut')
    const pair=row.mixes.find(m=>'mix-'+m.left+'-'+m.right===e.feed)
    const single=row.tracks.find(t=>String(t.slot)===e.feed)
    e.mission??=c.mission
    if(!single&&!pair || pair&&c.channels!==2 || row.tracks[0].m!==e.mission)throw Error('Feed or mission mismatch')
    e.stereo=!!pair
    const tracks=(pair?[pair.left,pair.right]:[single.slot]).map(s=>row.tracks.find(t=>t.slot===s))
    const sources=pair?.file?[{clean:pair.file,clean_sha256:pair.mix_sha256}]:tracks
    e.inputs=sources.map(t=>{
      if(!/^[-\w]+\.mp3$/.test(t.clean))throw Error('Unsafe path')
      return {file:e.scene==='odyssey'?join('public','return',t.clean):join('clips',e.scene,t.clean),sha256:t.clean_sha256}
    })
    for (const input of e.inputs) {
      const file=join(e.scene==='odyssey'?root:home,input.file)
      if(digest(await readFile(file))!==input.sha256)throw Error('Unexpected MP3 bytes for '+input.file)
    }
    e.at=cursor;e.end=cursor=round(e.at+e.to-e.from)
    e.get=round(clock(row.start)+e.from)
    e.links=(pair?[pair.left,pair.right]:[single.slot]).map(s=>row.tracks.find(t=>t.slot===s).source_time_url)

  }
  if(Math.abs(cursor-c.duration)>.00001)throw Error('Missing tape or extra audio')
  const last=[0,0]
  for(const [a,b,text,ch=0] of c.lines){
    if(!(a>=last[ch]&&b>a&&b<=cursor&&ch<c.channels&&text.trim()))throw Error('Invalid subtitle '+text)
    last[ch]=b
  }
  for(const [a,b,,ch=0] of c.lines){
    const e=c.events.find(e=>a>=e.at&&a<e.end)
    if(!e || e.card || b>e.end+.00001 || (ch&&!e.stereo))throw Error('Caption crosses a cut or uses the wrong ear')
  }
  c.readability=c.lines.map(([from,to,text])=>({text,from,to}))
  return {c,home,rate}
}

export async function cutAudio({c,home},out){
  const ff=await binary('ffmpeg')
  const planes=Array.from({length:c.channels},()=>new Float32Array(Math.round(c.duration*rate)))
  const interleaved=new Float32Array(planes[0].length*c.channels)
  for(const e of c.events){
    const inputs=e.inputs.flatMap(input=>['-i',join(e.scene==='odyssey'?root:home,input.file)])
    const merge=e.inputs.length===2?['-filter_complex','[0:a][1:a]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR']:[]
    const q=spawnSync(ff.path,['-nostdin','-v','error',...inputs,...merge,'-ss',String(e.from),'-t',String(round(e.to-e.from)),
      '-ar',String(rate),'-ac',e.stereo?'2':'1','-f','f32le','pipe:1'],{env:ff.env,maxBuffer:40e6})
    if(q.status!==0)throw Error(q.stderr.toString())
    const n=Math.round((e.end-e.at)*rate), data=new Float32Array(q.stdout.buffer,q.stdout.byteOffset,q.stdout.length/4)
    const sourceChannels=e.stereo?2:1, level=10**((e.gainDb??0)/20)
    if(Math.abs(n-data.length/sourceChannels)>1)throw Error('Audio length mismatch for '+e.scene)
    for(let i=0;i<n;i++){
      const ramp=Math.min(1,i/(.008*rate),(n-1-i)/(.012*rate))
      const pos=Math.round(e.at*rate)+i
      for(let j=0;j<c.channels;j++){
        const v=(data[i*sourceChannels+(e.stereo?j:0)]??0)*ramp*level
        planes[j][pos]=v
        interleaved[pos*c.channels+j]=v
      }
    }
  }
  const raw=join(out,'audio.f32le')
  await writeFile(raw,Buffer.from(interleaved.buffer))
  const input=['-nostdin','-hide_banner','-f','f32le','-ar',String(rate),'-ac',String(c.channels),'-i',raw]
  // One final gain over the edit, preserving pauses and the relative levels of split feeds.
  const meter=await run(ff.path,[...input,'-af','aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-f','null','-'],{env:ff.env})
  const m=JSON.parse(meter.stderr.match(/\{\s*"input_i"[\s\S]*?\}/)[0])
  const gain=Math.min(-16-Number(m.input_i),-1.9-Number(m.input_tp))
  if(!Number.isFinite(gain))throw Error('No speech in source')
  const audio=join(out,'audio.wav')
  await run(ff.path,[...input,'-af','aformat=channel_layouts=stereo,volume='+gain+'dB','-ac','2','-ar','48000','-c:a','pcm_s24le',audio],{env:ff.env})
  const cards=c.events.filter(e=>e.card).map(e=>[e.at,e.end,e.card.join('\n')])
  const vtt=[...c.lines,...cards].sort((a,b)=>a[0]-b[0]).map(([a,b,text,ch=0])=>{
    const ev=c.events.find(e=>a>=e.at&&a<e.end)
    return stamp(a)+' --> '+stamp(b)+'\n'+(ev.stereo?(ch===0?'[Left] ':'[Right] '):'')+text+'\n'
  }).join('\n')
  await writeFile(join(out,'captions.vtt'),'WEBVTT\n\n'+vtt)
  return {planes,audio,gain}
}
