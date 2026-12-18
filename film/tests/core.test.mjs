import test from 'node:test';
import assert from 'node:assert/strict';
import {validateConfig,readingWarnings} from '../scripts/core.mjs';
const shot={photo:'S69-39593',crop:[.5,.5,1]};
const original={duration:16,width:1080,height:1280,fps:30,mission:11,channels:1,posterTime:14,
  events:[{scene:'asc-support',feed:'20',from:33,to:49}],lines:[],
  scenes:[{...shot,id:'intro',start:0,end:3,reviewAt:1.5},{...shot,id:'rest',start:3,end:16,reviewAt:12}],readability:[]};
const copy=()=>structuredClone(original);
test('timing contract rejects gaps, overlaps, duplicate IDs and incomplete films',()=>{
  assert.equal(validateConfig(copy()).duration,16);
  for(const edit of [c=>c.scenes[1].start+=.1,c=>c.scenes[1].start-=.1,c=>c.scenes[1].id=c.scenes[0].id,c=>c.scenes.pop(),c=>c.posterTime=16,c=>c.scenes[0].reviewAt=3]){const c=copy();edit(c);assert.throws(()=>validateConfig(c));}
});
test('rejects unsupported output and dangerous or invalid audio/time inputs',()=>{
  for(const edit of [c=>c.width=1919,c=>c.width=1082,c=>c.height=0,c=>c.fps=24,c=>c.duration=Infinity,c=>c.duration=91,c=>c.mission=18,c=>c.events[0].to=0,c=>c.scenes[0].photo='../test',c=>c.events[0].feed='mix--19',c=>c.channels=3]){const c=copy();edit(c);assert.throws(()=>validateConfig(c));}
});
test('fractional frame-aligned durations survive floating point representation',()=>{const c=copy();c.duration=4.1;c.fps=30;c.posterTime=4;c.scenes=[{...shot,id:'single',start:0,end:4.1,reviewAt:2}];assert.equal(validateConfig(c).duration,4.1);c.duration=4.11;assert.throws(()=>validateConfig(c));});
test('reading holds warn without pretending to inspect the actual composition',()=>{const c=copy();assert.deepEqual(readingWarnings(c),[]);c.readability=[{text:'This sentence is far too long for this hold',from:0,to:.5}];validateConfig(c);assert.equal(readingWarnings(c).length,1);});
