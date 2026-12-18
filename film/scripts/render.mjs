import {join} from 'node:path'
import {writeFile,mkdir,readFile,unlink} from 'node:fs/promises'
import {randomUUID,createHash} from 'node:crypto'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {performance} from 'node:perf_hooks'
import {root,json,binary,readingWarnings,fingerprint} from './core.mjs'
import {sheet} from './sheet.mjs'
import {inspect} from './verify.mjs'
import {plan,cutAudio} from './tape.mjs'
import {localPlan} from './local.mjs'
import {makeFilm} from '../src/Film.tsx'

const started=performance.now()
const [mode,name='liftoff',directory]=process.argv.slice(2)
const id=name==='--local'?'local':name
if(!['stills','draft','final'].includes(mode))throw Error('Use stills, draft or final')
const selected=name==='--local'?await localPlan(directory):await plan(id),{c,rate}=selected
const runId=new Date().toISOString().replace(/[:.]/g,'-')+'-'+id+'-'+mode+'-'+randomUUID().slice(0,5)
const out=join(root,'out',runId)
await mkdir(out,{recursive:true})
const scale=mode==='final'?1:.5, fps=c.fps
const expected={width:c.width*scale,height:c.height*scale,duration:c.duration,fps,audio:true}
const hash=createHash('sha256').update(await fingerprint()).update(JSON.stringify(c)).digest('hex')
const receipt={runId,mode,title:c.title,sourceHash:hash,status:'running',expected,node:process.version,
  files:c.events,startedAt:new Date().toISOString(),paidGenerationCalls:0,modelCostUsd:null,
  warnings:readingWarnings(c),notes:['Speech-timed captions. Some rapid exchanges have short holds. The clock marks approximate mission time.','Photographs are illustrative. No voices or effects have been added.']}
const log=()=>json(join(out,'receipt.json'),receipt)
await log()
try{
 const {planes,audio,gain}=await cutAudio(selected,out)
 receipt.gainDb=gain
 await unlink(join(out,'audio.f32le'))
 const frame=await makeFilm(c,planes,rate,scale,root,selected.localPhoto)
 const still=(t,path)=>writeFile(path,frame(Math.round(t*fps)/fps).toBuffer('image/png'))
 await still(c.posterTime,join(out,'poster.png'))
 if(mode==='stills'){
   const times=[...new Set([0,c.posterTime,...c.scenes.flatMap(s=>[s.start,s.reviewAt]),...c.lines.map(([a,b])=>(a+b)/2)])].sort((a,b)=>a-b)
   const items=[]
   for(const [i,t] of times.entries()){
     const file='frame-'+String(i).padStart(2,'0')+'.png',path=join(out,file)
     await still(t,path);items.push({time:t,path,file})
   }
   await sheet(items,join(out,'contact-sheet.png'))
   await json(join(out,'frames.json'),items.map(({time,file})=>({time,file})))
 }else{
   const ff=await binary('ffmpeg')
   const file=join(out,'film.mp4')
   const encoder=spawn(ff.path,['-nostdin','-loglevel','error','-f','rawvideo','-pix_fmt','rgba','-s',expected.width+'x'+expected.height,
     '-framerate',String(fps),'-i','pipe:0','-i',audio,'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-threads','3',
     '-crf',mode==='final'?'16':'23','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709',
     '-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',file],{env:ff.env,stdio:['pipe','ignore','pipe']})
   let errors=''
   encoder.stderr.on('data',d=>{errors+=d})
   const closed=once(encoder,'close')
   try{
     for(let i=0;i<Math.round(c.duration*fps);i++){
       const buf=frame(i/fps).data()
       if(!encoder.stdin.write(buf))await once(encoder.stdin,'drain')
     }
   }finally{encoder.stdin.end()}
   if((await closed)[0]!==0)throw Error(errors)
   const verification=await inspect(file,expected)
   await json(join(out,'verification.json'),verification)
   if(!verification.passed)throw Error(verification.errors.join(', '))
   receipt.verificationPassed=true
   receipt.fileSha256=createHash('sha256').update(await readFile(file)).digest('hex')
   receipt.warnings.push(...verification.warnings)
 }
 receipt.status='complete'
}catch(e){receipt.status='failed';receipt.error=String(e);throw e}
finally{receipt.elapsedSeconds=+((performance.now()-started)/1000).toFixed(2);await log();console.log(out,receipt.status,receipt.elapsedSeconds+'s')}
