import {readFile,writeFile} from 'node:fs/promises';
import {PNG} from 'pngjs';
// Bitmap time labels avoid a system-font dependency in the contact sheet.
const GLYPHS={0:['111','101','101','101','111'],1:['010','110','010','010','111'],2:['111','001','111','100','111'],3:['111','001','111','001','111'],4:['101','101','111','001','001'],5:['111','100','111','001','111'],6:['111','100','111','101','111'],7:['111','001','010','010','010'],8:['111','101','111','101','111'],9:['111','101','111','001','111'],'.':['000','000','000','000','010']};
export async function sheet(items,path) {
  const decoded=await Promise.all(items.map(async i=>({...i,png:PNG.sync.read(await readFile(i.path))})));
  const width=480,height=270,label=26,cols=3;const output=new PNG({width:width*cols,height:(height+label)*Math.ceil(items.length/cols)});output.data.fill(255);
  decoded.forEach(({png,time},index)=>{const ox=index%cols*width,oy=Math.floor(index/cols)*(height+label);
    const scale=Math.min(width/png.width,height/png.height),dw=Math.round(png.width*scale),dh=Math.round(png.height*scale),padX=Math.floor((width-dw)/2),padY=Math.floor((height-dh)/2);
    for(let y=0;y<dh;y++)for(let x=0;x<dw;x++){const src=(Math.min(png.height-1,Math.floor(y/scale))*png.width+Math.min(png.width-1,Math.floor(x/scale)))*4;const dst=((oy+padY+y)*output.width+ox+padX+x)*4;png.data.copy(output.data,dst,src,src+4);}
    String(time.toFixed(2)).split('').forEach((char,j)=>{const glyph=GLYPHS[char];glyph?.forEach((row,y)=>[...row].forEach((v,x)=>{if(v==='1')for(let dy=0;dy<3;dy++)for(let dx=0;dx<3;dx++){const p=((oy+height+5+y*3+dy)*output.width+ox+10+j*13+x*3+dx)*4;output.data[p]=23;output.data[p+1]=32;output.data[p+2]=29;}}));});
  });
  await writeFile(path,PNG.sync.write(output));
}
