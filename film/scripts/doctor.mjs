import {binary} from './core.mjs'
import {plan} from './tape.mjs'
if(Number(process.versions.node.split('.')[0])<22)throw Error('Use Node 22+')
for (const name of ['ffmpeg','ffprobe']) console.log(name, (await binary(name)).path)
for (const id of ['liftoff','softball','stereo','answer','main']) {
 const {c}=await plan(id)
 console.log(c.title,c.duration+' seconds',c.channels+' channel(s)',c.events.length+' verified source ranges')
}
