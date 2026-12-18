import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp,writeFile,readFile,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {PNG} from 'pngjs';
import {sheet} from '../scripts/sheet.mjs';
test('contact sheet preserves square and portrait aspect ratio with letterboxing',async()=>{
  const temp=await mkdtemp(join(tmpdir(),'launch-sheet-'));
  try{
    for(const [width,height] of [[100,100],[100,200]]){
      const input=new PNG({width,height});for(let p=0;p<input.data.length;p+=4){input.data[p]=255;input.data[p+1]=0;input.data[p+2]=0;input.data[p+3]=255;}
      const path=join(temp,'input.png'),out=join(temp,'sheet.png');await writeFile(path,PNG.sync.write(input));await sheet([{time:0,path}],out);const result=PNG.sync.read(await readFile(out));
      let xMin=Infinity,xMax=-1,yMin=Infinity,yMax=-1;
      for(let y=0;y<270;y++)for(let x=0;x<480;x++){const p=(y*result.width+x)*4;if(result.data[p]===255&&result.data[p+1]===0){xMin=Math.min(xMin,x);xMax=Math.max(xMax,x);yMin=Math.min(yMin,y);yMax=Math.max(yMax,y);}}
      assert.ok(Math.abs((xMax-xMin+1)/(yMax-yMin+1)-width/height)<.01);
    }
  }finally{await rm(temp,{recursive:true,force:true});}
});
