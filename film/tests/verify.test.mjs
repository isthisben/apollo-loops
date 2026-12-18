import test from 'node:test';
import assert from 'node:assert/strict';
import {metadataErrors} from '../scripts/verify.mjs';
const expected={width:1920,height:1080,fps:60,duration:16,audio:false};
const valid=()=>({streams:[{codec_type:'video',codec_name:'h264',pix_fmt:'yuv420p',width:1920,height:1080,avg_frame_rate:'60/1',duration:'16.0',nb_frames:'960'}],format:{duration:'16.0'}});
test('metadata gate fails closed on missing, non-finite and invalid numeric values',()=>{
  assert.deepEqual(metadataErrors(valid(),expected),[]);
  for(const mutate of [m=>m.streams[0].avg_frame_rate='0/0',m=>m.streams[0].avg_frame_rate='N/A',m=>delete m.streams[0].avg_frame_rate,m=>m.streams[0].duration='N/A',m=>{delete m.streams[0].duration;m.format.duration='N/A';},m=>m.streams[0].nb_frames='N/A']){const m=valid();mutate(m);assert.ok(metadataErrors(m,expected).length);}
});
