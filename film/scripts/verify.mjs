import {readFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {binary,run,json} from './core.mjs';

export function metadataErrors(metadata,expected) {
  const video=metadata.streams?.find(s=>s.codec_type==='video');const audio=metadata.streams?.find(s=>s.codec_type==='audio');const errors=[];
  if(!video)errors.push('Video stream missing');
  if(video){
    if(video.codec_name!=='h264'||video.pix_fmt!=='yuv420p')errors.push('Expected broadly compatible H.264/yuv420p');
    if(video.width!==expected.width||video.height!==expected.height)errors.push('Output dimensions do not match requested render');
    const [a,b]=String(video.avg_frame_rate??'').split('/').map(Number);if(!Number.isFinite(a)||!Number.isFinite(b)||b<=0||a<=0||Math.abs(a/b-expected.fps)>.01)errors.push('Frame rate missing, invalid or mismatched');
    const duration=Number(video.duration??metadata.format?.duration);if(!Number.isFinite(duration)||Math.abs(duration-expected.duration)>1/expected.fps+.025)errors.push('Video duration missing, invalid or mismatched');
    if(video.nb_frames!==undefined&&(!Number.isFinite(Number(video.nb_frames))||Number(video.nb_frames)!==Math.round(expected.duration*expected.fps)))errors.push('Video frame count mismatch');
  }
  if(expected.audio&&!audio)errors.push('Expected soundtrack is missing');
  if(!expected.audio&&audio)errors.push('Unexpected audio track in silent render');
  if(audio){const duration=Number(audio.duration??metadata.format?.duration);if(!Number.isFinite(duration)||Math.abs(duration-expected.duration)>.1)errors.push('Audio/video duration missing, invalid or mismatched');
    const a=Number(audio.start_time??0),v=Number(video?.start_time??0);if(!Number.isFinite(a)||!Number.isFinite(v)||Math.abs(a-v)>.05)errors.push('Audio/video stream start offsets invalid or differ by >50ms');}
  return errors;
}
export async function inspect(file,expected) {
  const ffprobe=await binary('ffprobe');const ffmpeg=await binary('ffmpeg');
  const raw=await run(ffprobe.path,['-v','error','-show_format','-show_streams','-of','json',file],{env:ffprobe.env});
  const metadata=JSON.parse(raw.stdout);const video=metadata.streams.find(s=>s.codec_type==='video');const audio=metadata.streams.find(s=>s.codec_type==='audio');
  const errors=metadataErrors(metadata,expected),warnings=[];
  let loudness=null;
  if(audio){
    const measured=await run(ffmpeg.path,['-hide_banner','-i',file,'-vn','-af','loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-f','null','-'],{env:ffmpeg.env});
    const block=measured.stderr.match(/\{\s*"input_i"[\s\S]*?\}/);if(!block)errors.push('Could not measure audio loudness');
    else {loudness=JSON.parse(block[0]);const integrated=Number(loudness.input_i),peak=Number(loudness.input_tp);
      if(!Number.isFinite(integrated)||!Number.isFinite(peak))errors.push('Silent or invalid audio measurement');
      else {if(peak>-.5)errors.push(`Encoded audio true peak is too high: ${peak} dBTP`);if(integrated< -18.5||integrated> -13.5)warnings.push(`Integrated loudness ${integrated} LUFS; target around -16`);}
    }
  }
  await run(ffmpeg.path,['-v','error','-i',file,'-c:v','rawvideo','-c:a','pcm_s16le','-f','null','-'],{env:ffmpeg.env});
  return {passed:errors.length===0,expected,actual:{width:video?.width,height:video?.height,fps:video?.avg_frame_rate,duration:video?.duration,frames:video?.nb_frames,bytes:Number(metadata.format.size),audio:!!audio},loudness,errors,warnings,limits:['Technical checks do not certify design quality, product truth, actual event-to-sound alignment or perceptual audio quality.','Inspect playback, phone readability and transitions before publishing.']};
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url)) {
  const file=process.argv[2];if(!file)throw Error('Usage: npm run verify -- out/<run>/film.mp4 (requires sibling receipt.json)');
  const {dirname,join}=await import('node:path');const receipt=JSON.parse(await readFile(join(dirname(resolve(file)),'receipt.json'),'utf8'));
  const report=await inspect(resolve(file),receipt.expected);await json(join(dirname(resolve(file)),'verification.json'),report);console.log(JSON.stringify(report,null,2));if(!report.passed)process.exitCode=1;
}
