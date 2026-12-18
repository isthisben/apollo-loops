import {readFile, readdir, mkdir, writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {dirname, join, resolve, relative} from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawn} from 'node:child_process';

export const root=resolve(dirname(fileURLToPath(import.meta.url)), '..');
export function validateConfig(c) {
  const finite=(v,min,max)=>Number.isFinite(v)&&v>=min&&v<=max;
  if(!c || !finite(c.duration,4,90)|| ![30,60].includes(c.fps)) throw Error('duration must be 4–90 seconds; fps must be 30 or 60');
  if(Math.abs(c.duration*c.fps-Math.round(c.duration*c.fps))>1e-6) throw Error('duration must end on an exact frame');
  if(![c.width,c.height].every(n=>Number.isInteger(n)&&n>=240&&n<=3840&&n%4===0)) throw Error('width and height must be multiples of four, 240–3840 (even half-size drafts)');
  if(![1,2].includes(c.channels)||!Number.isInteger(c.mission)||!finite(c.mission,1,17))throw Error('Choose a mono or stereo Apollo recording');
  if(!Array.isArray(c.events)||!c.events.length||!Array.isArray(c.lines))throw Error('Missing tape cuts or captions');
  for(const e of c.events) {
    if (e?.mission!==undefined && (!Number.isInteger(e.mission)||!finite(e.mission,1,17))) throw Error('Invalid mission')
    if (e?.gainDb!==undefined && !finite(e.gainDb,-24,12)) throw Error('Invalid gain')
    if(e?.labels && (!Array.isArray(e.labels)||e.labels.length!==2||e.labels.some(x=>typeof x!=='string'||!x.trim()||x.length>29)))throw Error('Invalid stereo labels')
    if (e?.card && (!Array.isArray(e.card)||e.card.length!==2||e.card.some(x=>typeof x!=='string'||!x.trim())))throw Error('Invalid context card')
    if(!e||!/^[-a-z0-9]+$/.test(e.scene)||!/^([0-9]+|mix-[0-9]+-[0-9]+)$/.test(e.feed)||!finite(e.from,0,Infinity)||!Number.isFinite(e.to)||e.to<=e.from)throw Error('Invalid tape event');
  }
  if(!finite(c.posterTime,0,c.duration-1/c.fps)) throw Error('posterTime outside film');
  if(!Array.isArray(c.scenes)||!c.scenes.length||c.scenes.length>30) throw Error('scenes must contain 1–30 entries');
  let cursor=0; const ids=new Set();
  for(const s of c.scenes) {
    if(!s||!(/^[a-z][a-z0-9-]*$/).test(s.id)||ids.has(s.id))throw Error('scene IDs must be unique lowercase identifiers');
    if(!finite(s.start,0,c.duration)||!finite(s.end,s.start+1/c.fps,c.duration)||Math.abs(s.start-cursor)>1e-6)throw Error('scenes must partition the film without gaps or overlaps');
    if(!finite(s.reviewAt,s.start,s.end-1/c.fps))throw Error('scene reviewAt must be inside scene');
    if(![s.start,s.end].every(t=>Math.abs(t*c.fps-Math.round(t*c.fps))<1e-6))throw Error('scene boundaries must fall on frames');
    ids.add(s.id);cursor=s.end;
  }
  if(Math.abs(cursor-c.duration)>1e-6)throw Error('scenes must cover full duration');
  for(const s of c.scenes){
    if (!/^[a-z0-9-]+$/i.test(s.photo??'')||!Array.isArray(s.crop)||s.crop.length!==3||!finite(s.crop[0],0,1)||!finite(s.crop[1],0,1)||!finite(s.crop[2],.1,10))throw Error('Invalid photo ID or crop');
  }
  return c;
}
export function readingWarnings(c){return c.readability.flatMap(r=>{const needed=r.text.trim().split(/\s+/).length*.3;return r.to-r.from<needed?[`Short reading hold: ${JSON.stringify(r.text)} (${(r.to-r.from).toFixed(2)}s; guideline ${needed.toFixed(2)}s)`]:[];});}
export function run(command,args,options={}) {
  return new Promise((res,rej)=>{
    const child=spawn(command,args,{cwd:root,env:process.env,...options,stdio:['ignore','pipe','pipe']});let stdout='',stderr='';
    child.stdout.on('data',x=>{stdout+=x;if(stdout.length>8_000_000)child.kill();});child.stderr.on('data',x=>{stderr=(stderr+x).slice(-2_000_000);});
    const timer=setTimeout(()=>child.kill('SIGTERM'),options.timeout??600_000);
    child.on('error',e=>{clearTimeout(timer);rej(e);});child.on('close',code=>{clearTimeout(timer);code===0?res({stdout,stderr}):rej(Error(`${command} exited ${code}: ${stderr.slice(-4000)}`));});
  });
}
export async function binary(name) {
  const override=process.env[name==='ffmpeg'?'FFMPEG_PATH':'FFPROBE_PATH'];
  if(override){await run(override,['-version']);return {path:override,env:process.env};}
  try{await run(name,['-version']);return {path:name,env:process.env};}catch{}
  throw Error(`${name} not found. Install FFmpeg or set ${name==='ffmpeg'?'FFMPEG_PATH':'FFPROBE_PATH'} to a working executable.`);
}
export async function fingerprint() {
  const hash=createHash('sha256');
  async function walk(path){for(const e of (await readdir(path,{withFileTypes:true})).sort((a,b)=>a.name.localeCompare(b.name))){const p=join(path,e.name);if(e.isSymbolicLink())throw Error(`Symlinks not supported in render inputs: ${p}`);if(e.isDirectory())await walk(p);else if(e.isFile()){hash.update(relative(root,p));hash.update(await readFile(p));}}}
  for(const d of ['src','public','scripts'])await walk(join(root,d));
  for(const f of ['film.config.json','softball.config.json','stereo.config.json','answer.config.json','main.config.json','package.json','package-lock.json']){hash.update(f);hash.update(await readFile(join(root,f)));}
  return hash.digest('hex');
}
export async function json(path,value){await mkdir(dirname(path),{recursive:true});await writeFile(path,JSON.stringify(value,null,2)+'\n');}
