/** Documentary plates, selected captions and a trace of the actual PCM. No browser. */
import {createCanvas, GlobalFonts, loadImage, type Canvas, type SKRSContext2D as Ctx} from '@napi-rs/canvas'
import {join} from 'node:path'

type Scene = {start:number;end:number;photo:string;crop:number[]}
type Line = [number, number, string, number?]
type Event = {at:number;end:number;get:number;jump?:string;mission:number;stereo:boolean;card?:[string,string];labels?:[string,string]}
type Film = {width:number;height:number;mission:number;context:string;channels:number;
  lines:Line[]; scenes:Scene[];events:Event[]}
const paper='#f8f6ed', ink='#0b0c0c', amber='#ffbe69', ice='#a4d5e0'
const typefaces = [
  ['dm-sans',600,'Label'],['dm-sans',500,'Text'],['ibm-plex-mono',500,'Clock'],
  ['source-serif-4',500,'Book'],
] as const
const clamp=(x:number,l:number,h:number)=>Math.max(l,Math.min(x,h))
const pad=(n:number,d=2)=>String(Math.floor(n)).padStart(d,'0')
const timecode=(s:number)=>pad(s/3600,3)+':'+pad((s/60)%60)+':'+pad(s%60)

function write(p:Ctx,label:string,x:number,baseline:number,font:string,size:number,
  fill:string,alignment:CanvasTextAlign='center',space=0) {
  p.font=size+'px '+font
  p.textAlign=alignment
  p.textBaseline='alphabetic'
  p.fillStyle=fill
  p.letterSpacing=space+'px'
  p.fillText(label,x,baseline)
}

function caption(p:Ctx,line:string,mid:number,maxSize:number,face='Book'){
  const lines=line.split('\n')
  if(lines.length===3){maxSize=Math.min(maxSize,65);mid+=12}
  p.font=maxSize+'px '+face
  p.letterSpacing='-1.25px'
  const w=Math.max(...lines.map(s=>p.measureText(s).width))
  const size=Math.min(maxSize, Math.floor(maxSize*948/Math.max(1,w)))
  if(size<45) throw Error('Caption too wide to read on a phone: '+line)
  for(const [i,s] of lines.entries()) {
    const y=mid+(i-(lines.length-1)/2)*size*1.12+size*.30
    write(p,s,540,y,face,size,paper,'center',-1.25)
  }
}

function fade(p:Ctx,a:number,b:number,stops:[number,string][]) {
  const g=p.createLinearGradient(0,a,0,b)
  for (const [t,color] of stops) g.addColorStop(t,color)
  p.fillStyle=g
  p.fillRect(0,a,1080,b-a)
}

/** The plot covers 2.2 seconds. Every bar takes the peaks in its own time bin.
 * The center is the current playback sample, brightening independently of volume. */
function trace(data:Float32Array,rate:number) {
  const bins=360, distance=2.2/bins, samples=Math.round(rate*distance)
  const peaks: number[]=[]
  for(let i=0;i<data.length;i+=samples){
    let high=0,energy=0
    for(let j=i;j<Math.min(data.length,i+samples);j++){
      const n=Math.abs(data[j]); high=Math.max(high,n); energy+=n*n
    }
    peaks.push(.56*high+.44*Math.sqrt(energy/samples))
  }
  const norm=[...peaks].sort((a,b)=>a-b)[Math.floor(peaks.length*.993)]||1
  return (p:Ctx,t:number,mid:number,color:string,amp:number,from:number,to:number)=>{
    const x0=66,w=948,index=t*rate/samples
    p.fillStyle=color
    p.globalAlpha=.38;p.fillRect(x0,mid-.85,w,1.7)
    for(let n=Math.floor(index-bins/2);n<=index+bins/2;n++) {
      const dx=(n-index)/bins
      const x=540+dx*w
      if(x<x0 || n*samples/rate<from || n*samples/rate>=to || !peaks[n])continue
      const edge=clamp((.5-Math.abs(dx))/.095,0,1)
      const h=amp*edge*Math.min(1.16,Math.pow(peaks[n]/norm,.84))
      p.globalAlpha=(.28+.72*Math.exp(-10*dx*dx))*(dx>.02?.63:1)
      p.fillRect(x-1.03,mid-h,2.1,h*2)
    }
    p.globalAlpha=1
    p.fillStyle=paper;p.fillRect(539,mid-amp*.85,2,amp*1.7)
  }
}

export async function makeFilm(c:Film, pcm:Float32Array[], rate:number,scale:number,root:string,localPhoto?:string){
  for(const [font,weight,alias] of typefaces) {
    const file=join(root,'node_modules/@fontsource',font,'files',font+'-latin-'+weight+'-normal.woff')
    if(!GlobalFonts.registerFromPath(file,alias))throw Error('Missing local font '+file)
  }
  const traces=pcm.map(a=>trace(a,rate))
  const eventAt=(t:number)=>c.events.find(e=>t>=e.at&&t<e.end)!
  const canvas=createCanvas(c.width*scale,c.height*scale), p=canvas.getContext('2d')
  p.scale(scale,scale)
  const plates=new Map<string,Canvas>()
  const key=(s:Scene,stereo:boolean)=>s.photo+'/'+s.crop.join('/')+'/'+stereo
  for(const s of c.scenes) {
    const stereo=eventAt(s.start).stereo
    if(plates.has(key(s,stereo)))continue
    const img=await loadImage(localPhoto??join(root,'public/stills',s.photo+'.jpg'))
    const plate=createCanvas(canvas.width,canvas.height), q=plate.getContext('2d')
    q.scale(scale,scale)
    q.fillStyle=ink;q.fillRect(0,0,c.width,c.height)
    const [cx,cy,z]=s.crop, H=stereo?572:878
    const isEagle=s.photo==='as11-40-5927'
    const k=Math.max(1080/img.width,H/img.height)*Math.max(1,z)
    const w=img.width*k,h=img.height*k
    const x=clamp(540-cx*w,1080-w,0), y=isEagle?66:clamp(H/2-cy*h,H-h,0)
    if(isEagle){q.fillStyle='#020203';q.fillRect(0,0,1080,H)}
    q.imageSmoothingQuality='high'
    q.drawImage(img,x,y,w,h)
    q.fillStyle='rgba(10,11,11,0.19)';q.fillRect(0,0,c.width,H)
    fade(q,0,Math.min(290,H/2),[[0,'rgba(4,5,5,.88)'],[.32,'rgba(4,5,5,.59)'],[1,'rgba(4,5,5,0)']])
    fade(q,H*.51,H,[[0,'rgba(11,12,12,0)'],[.24,'rgba(11,12,12,.06)'],[.58,'rgba(11,12,12,.39)'],[.86,'rgba(11,12,12,.89)'],[1,ink]])
    q.fillStyle=ink;q.fillRect(0,H,c.width,1280-H)
    plates.set(key(s,stereo),plate)
  }
  return (t:number)=>{
    const s=c.scenes.find(s=>t>=s.start&&t<s.end)!
    const ev=eventAt(t),stereo=ev.stereo
    p.drawImage(plates.get(key(s,stereo))!,0,0,c.width,c.height)
    write(p,'APOLLO '+ev.mission,62,86,'Label',35,paper,'left',3)
    write(p,c.context,317,86,'Text',33,'#d7d6ce','left',-.7)
    if(ev.card) {
      const [tag,title]=ev.card
      write(p,tag.toUpperCase(),540,886,'Label',31,amber,'center',1.85)
      p.font='58px Book'
      p.letterSpacing='-1.25px'
      const size=Math.min(62,Math.floor(58*956/p.measureText(title).width))
      if(size<46)throw Error('Context line too long: '+title)
      write(p,title,540,988,'Book',size,paper,'center',-1.25)
      traces[0](p,t,1106,amber,43,ev.at,ev.end)
      return canvas
    }
    const jump=ev.jump&&t-ev.at<2.1
    write(p,jump?ev.jump!:'T+'+timecode(ev.get+t-ev.at),1017,85,'Clock',30,jump?amber:paper,'right',.25)
    for(const [i,draw] of traces.entries()) {
      if(!stereo&&i>0)break
      const ln=c.lines.find(([a,b,,ch])=>(ch||0)===i&&a<=t&&t<b)
      if(!stereo) {
        draw(p,t,864,amber,63,ev.at,ev.end)
        if(ln)caption(p,ln[2],1060,77)
      } else {
        const y=i===0?552:919
        const hue=i===0?amber:ice
        const side=i===0?'LEFT':'RIGHT'
        write(p,ev.labels?side+'   /   '+ev.labels[i].toUpperCase():side,540,y,'Clock',28,hue,'center',1.8)
        draw(p,t,y+80,hue,51,ev.at,ev.end)
        if(ln)caption(p,ln[2],y+217,61)
      }
    }
    return canvas
  }
}
