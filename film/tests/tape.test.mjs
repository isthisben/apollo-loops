import test from 'node:test'
import assert from 'node:assert/strict'
import {join} from 'node:path'
import {readFile} from 'node:fs/promises'
import {root} from '../scripts/core.mjs'
import {plan} from '../scripts/tape.mjs'
const words=s=>s.toLowerCase().replaceAll('[unintelligible]','').match(/[a-z0-9]+/g)??[]
for (const id of ['liftoff','softball','stereo','answer','main']) test(id+': edits match the annotated words on each feed, in order',async()=>{
 const {c,home}=await plan(id)
 const stories=JSON.parse(await readFile(join(home,'src/stories.json'),'utf8'))
 const scenes=new Map(stories.flatMap(b=>b.scenes.map(s=>[s.slug,s])))
 scenes.set('odyssey',JSON.parse(await readFile(join(root,'public/return/odyssey.json'),'utf8')))
 // The acknowledgement just after the selected transcript ends is audible in the longer film cut.
 const stir=scenes.get('stir-talk')
 stir.cues.push({s:17,a:31.56,b:31.85,w:'Right.'})
 for(let ch=0;ch<c.channels;ch++){
  const original=c.events.flatMap(e=>{
   if(e.card||(!e.stereo&&ch===1))return []
   const channel=Number(e.stereo?e.feed.split('-')[1+ch]:e.feed)
   return scenes.get(e.scene).cues.filter(q=>q.s===channel&&q.a>=e.from&&q.a<e.to).flatMap(q=>words(q.w))
  })
  const titles=c.lines.filter(l=>(l[3]||0)===ch).flatMap(l=>words(l[2]))
  assert.ok(original.length)
  assert.deepEqual(titles,original)
 }
 for(const s of c.scenes)assert.match(s.photo,/^[a-z0-9-]+$/i)
})
test('main: all five cards in order, two exact jump labels and one concurrent split',async()=>{
 const {c}=await plan('main')
 assert.deepEqual(c.events.filter(e=>e.card).map(e=>e.scene),['asc-support','stir-talk','seven','gone','thanks'])
 assert.equal(c.duration,75)
 assert.equal(c.events.filter(e=>e.stereo).length,1)
 for(const [i,e] of c.events.entries())if(e.jump){
  const prev=c.events[i-1]
  const skip=Math.round(e.get-(prev.get+prev.to-prev.from))
  assert.equal(e.jump,Math.floor(skip/60)+'m '+skip%60+'s later')
 }
})
