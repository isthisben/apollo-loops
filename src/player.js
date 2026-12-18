'use strict';
const byId=id=>document.getElementById(id);
const {stories,totals}=JSON.parse(byId('data').textContent);
const directory=stories.flatMap(b=>b.scenes.map(s=>({b,s})));
const num=x=>String(x).padStart(2,'0');
const el=(tag,cls='',txt='')=>{const n=document.createElement(tag);if(cls)n.className=cls;n.textContent=txt;return n};
function link(label,href,action) {
  const a=el('a','',label);a.href=href;
  if(action==='save')a.setAttribute('download','');
  else if(/^https:/.test(href)){a.rel='noopener noreferrer';a.target='_blank'}
  return a;
}
function buttons(id,a){byId(id).replaceChildren(...a)}
function word(id,t){byId(id).textContent=t}
function join(t,s){return num(t.slot)+' · '+t.display}
function parse(k){const [h,m,s]=k.split(':').map(Number);return h*3600+m*60+s}
function clock(time){let t=Math.max(0,Math.floor(time));return String(Math.floor(t/3600)).padStart(3,'0')+':'+num(Math.floor(t/60)%60)+':'+num(t%60)}
function parts(){const hash=location.hash.slice(1);return (hash==='home'||hash==='going-home'?'retain/29/24.5':hash).split('/')}
function currentHash(){const [k]=parts();return directory.find(d=>d.s.slug===k)||directory.find(d=>d.b.id===k)||directory[0]}
const points={'never-got':33,'order-log':41,'hard-copy':29,'best-time':24,printing:12,copies:8,six:16,passed:7,short:13,rate:37,dozen:6,bug:3,patch:22,'back-here':11,seven:9,stuffy:4,budget:8,load:7,'last-water':26,whitehouse:5,briefing:5,arithmetic:35,costing:21,operator:16,unplug:11,'asc-support':33,'asc-listen':7,'asc-right':24,'asc-add':8,'asc-correction':18,'asc-answer':16,'asc-concur':17,'asc-winner':5,'asc-load':11,
 retain:19,tapes:9,holding:28,noise:10,open:8,'stir-talk':12,cutaway:13,wake:3,shave:5,longlanding:40,disbelief:8,gone:12,'numbers-first':16,radar:7,correction:12,
 arm:9,pencil:4,tv:25,bowling:5,wife:6,prelude:11,retro:5,boss:9,confusion:35,thanks:4};
function marks(t){return Math.floor(t/60)+':'+num(Math.floor(t%60))}
function high(){
 const p=points[s.slug],button=byId('highlight');
 button.hidden=!p||modeId.startsWith('mix-')||source!==s.tracks[0].slot;
 byId('hint').hidden=!button.hidden;
 if(!button.hidden){button.textContent='Play from '+marks(p);button.onclick=()=>route(modeId,p,true)}
}
let b,s,source=0,modeId='',base=0,rows=[],now=[],sequence=0;
let changing=false,changedAt=0,pending=null;
const player=byId('audio'),slot=byId('which'),follow=byId('follow'),only=byId('only');
const pagePath=()=> 'clips/'+s.slug+'/';
const track=n=>s.tracks.find(z=>z.slot===n);
const ids=()=>modeId.startsWith('mix-')?modeId.slice(4).split('-').map(Number):[source];
const entry=()=>s.mixes.find(z=>'mix-'+z.left+'-'+z.right===modeId);
function filtered(){return stories.filter(a=>!byId('mission').value||String(a.m)===byId('mission').value)}
function catalog(){
 const list=filtered();
 buttons('ranked',list.map(x=>{
  let a=link('','#'+x.scenes[0].slug),n=el('span','name',x.title);
  if(x===b)a.setAttribute('aria-current','page');
  n.append(el('span','meta','Apollo '+x.m+' · '+x.scenes[0].get));
  a.append(el('span','num',num(x.rank)),n);return a;
 }));
 buttons('jump',list.map(x=>new Option(num(x.rank)+'  '+x.title,x.scenes[0].slug,false,x===b)));
}
function sourceOptions() {
 const singles=el('optgroup');singles.label='One feed at a time';
 for(const t of s.tracks) singles.append(new Option(join(t),'slot-'+t.slot));
 slot.replaceChildren(singles);
 if(s.mixes.length){
  const mixes=el('optgroup');mixes.label='Headphones · left / right';
  for(const x of s.mixes)mixes.append(new Option('L '+num(x.left)+' '+track(x.left).display+' / R '+num(x.right)+' '+track(x.right).display,'mix-'+x.left+'-'+x.right));
  slot.append(mixes);
 }
}
function record(t) {
 const d=el('div','source');
 d.append(el('h4','',join(t)+'   /   '+t.tape_channel),el('code','',t.wav));
 d.append(el('p','offset',t.wav_start_seconds.toFixed(4)+'–'+t.wav_end_seconds.toFixed(4)+' s in file · bytes '+t.byte0+'–'+t.byte1+' inclusive · '+t.sr.toLocaleString('en-US')+' Hz'));
 const row=el('div','sourceBtns');
 row.append(link('Clean MP3',pagePath()+t.clean,'save'),link('Archive item ↗',t.archive),link('Full WAV ↗',t.source_time_url));
 if(t.play)row.append(link('Mission player ↗',t.play));
 d.append(row);return d;
}
function position(){return changing&&pending!==null?pending:player.currentTime||0}
let pairURL='',pairKey='',localFiles=new Map();
const local=location.protocol==='file:';
byId('folder').addEventListener('change',event=>{
  localFiles=new Map(Array.from(event.target.files).filter(f=>f.name.endsWith('-clean.mp3')).map(f=>[f.name,f]));
  if(entry()&&!entry().file)route(modeId,position(),true);
});
// Decode equal-length mono sources onto a common 16 kHz timeline. A single
// interleaved buffer keeps both ears on the same clock through seeks and rate changes.
async function makeStereo(paths,duration){
 const rate=16000, frames=Math.round(duration*rate);
 const decoder=new OfflineAudioContext(1,1,rate);
 const tracks=await Promise.all(paths.map(async path=>{
   const file=localFiles.get(path.split('/').pop());
   const source=local?file:await fetch(path,{credentials:'same-origin'});
   if(!source || (!local&&!source.ok))throw Error('Missing audio');
   const channel=await decoder.decodeAudioData(await source.arrayBuffer());
   if(channel.numberOfChannels!==1||Math.abs(channel.length-frames)>.12*rate)throw Error('Unexpected mono source');
   return channel.getChannelData(0)
 }));
 const wav=new ArrayBuffer(44+frames*4), view=new DataView(wav);
 function tag(offset,label){for(let j=0;j<label.length;j++)view.setUint8(offset+j,label.charCodeAt(j))}
 const u32=(i,x)=>view.setUint32(i,x,true),u16=(i,x)=>view.setUint16(i,x,true);
 tag(0,'RIFF');u32(4,wav.byteLength-8);tag(8,'WAVEfmt ');u32(16,16);u16(20,1);u16(22,2);
 u32(24,rate);u32(28,rate*4);u16(32,4);u16(34,16);tag(36,'data');u32(40,wav.byteLength-44);
 for(let i=0;i<frames;i++)for(let ch=0;ch<2;ch++){
   const sample=Math.round((tracks[ch][i]||0)*32768);
   view.setInt16(44+4*i+2*ch,Math.max(-32768,Math.min(32767,sample)),true)
 }
 return new Blob([wav],{type:'audio/wav'})
}
function logError(msg){word('error',msg);byId('error').hidden=!msg}
function start(seq){
 const p=player.play();
 if(p)p.catch(e=>{if(seq===sequence && e.name!=='AbortError')logError('Playback did not start. Press Play or open the audio file below.')});
}
async function route(choice,secs,run){
 const seq=++sequence,wasRate=player.playbackRate;
 modeId=choice;source=Number(choice.split('-')[1]);
 const t=track(source),v=entry(),generated=v&&!v.file;
 slot.value=modeId;byId('localMix').hidden=true;
 byId('original').hidden=!!v;byId('original').href=t.source_time_url;
 const f=generated?s.slug+'-L'+num(v.left)+'-R'+num(v.right)+'.wav':v?v.file:t.clean;
 const key=pagePath()+f;
 let clip=key;
 word('hint',v?'Left '+num(v.left)+' '+track(v.left).display+'  /  Right '+num(v.right)+' '+track(v.right).display:s.mixes.length?'Choose a stereo pair in the channel menu.':'Noise reduction · original speech');
 const download=byId('download');download.hidden=true;high();
 const mediaSec=Math.min(Math.max(0,secs),s.d-.04);
 logError('');changing=true;pending=mediaSec;changedAt=performance.now();
 if(pairURL&&key!==pairKey){URL.revokeObjectURL(pairURL);pairURL='';pairKey=''}
 player.hidden=false;
 if(generated){
  if(!pairURL){
   player.pause();player.onloadedmetadata=null;player.onerror=null;player.removeAttribute('src');player.load();
   const files=[track(v.left).clean,track(v.right).clean];
   if(local&&!files.every(name=>localFiles.has(name))){
    byId('localMix').hidden=false;player.hidden=true;
    if(localFiles.size)logError('Choose the clips folder that contains both feeds.');
    paint(false);return
   }
   word('hint','Preparing synchronized audio…');
   try{
    const audio=await makeStereo(files.map(file=>pagePath()+file),s.d);
    if(seq!==sequence)return;
    pairURL=URL.createObjectURL(audio);pairKey=key;
   }catch(error){
    if(seq===sequence){changing=false;pending=null;logError('Could not combine both channels. Check the clips folder or try a single channel.');word('hint','')}
    return
   }
  }
  clip=pairURL;
  word('hint','Left '+num(v.left)+' '+track(v.left).display+'  /  Right '+num(v.right)+' '+track(v.right).display);
 }
 download.href=clip;download.download=f;download.hidden=false;
 word('download',generated?'Save stereo WAV':'Save MP3');
 const arrive=()=>{
  if(seq!==sequence)return;
  if(Number.isFinite(player.duration))player.currentTime=Math.max(0,Math.min(mediaSec,player.duration-.03));
  player.playbackRate=wasRate;changing=false;pending=null;paint(true)
 };
 if(player.getAttribute('src')===clip&&player.readyState>=1){
  arrive();if(run)start(seq);else player.pause();
 }else{
  player.pause();player.onloadedmetadata=arrive;
  player.onerror=()=>{if(seq===sequence){changing=false;pending=null;logError('The audio could not load. Keep index.html beside the extracted clips folder.')}};
  player.src=clip;player.load();
  if(run)start(seq);
 }
 paint(false)
}
function change(choice){
 const p=player.ended?0:position(),run=!player.paused&&!player.ended;
 route(choice,p,run)
}
function hear(c){
 const contained=ids().includes(c.s);
 const choice=contained?modeId:'slot-'+c.s;
 route(choice,Math.max(0,c.a-.22),true)
}
function cue(c){
 const n=el('button','cue');n.type='button';
 n.append(el('span','time',clock(base+c.a+.5)),el('span','channel',join(track(c.s))));
 let body=el('span','spoken');
 for(const frag of c.w.split(/(\[unintelligible\])/g)){
  if(frag==='[unintelligible]')body.append(el('span','inaudible',frag));
  else body.append(document.createTextNode(frag))
 }
 n.append(body);n.addEventListener('click',()=>hear(c));return n;
}
let lastCue=-1;
function paint(allowScroll){
 if(!s)return;
 const time=position();word('get',clock(base+time+.0001));
 const got=ids();let iBest=-1;
 for(let i=0;i<rows.length;i++){
  const q=s.cues[i],n=rows[i],on=time>=q.a&&time<q.b,audible=on&&got.includes(q.s);
  const hide=only.checked&&!got.includes(q.s);if(hide!==n.hidden)n.hidden=hide;
  n.classList.toggle('live',on);n.classList.toggle('audible',audible);
  if(audible)iBest=i
 }
 if(iBest>=0&&iBest!==lastCue){
  if(allowScroll&&follow.checked&&!player.paused&&!changing&&performance.now()-changedAt>180){
   const n=rows[iBest],rect=n.getBoundingClientRect(),dock=byId('desk').getBoundingClientRect(),v=window.innerHeight;
   if(dock.bottom>0&&dock.top<v&&(rect.top<dock.bottom+4||rect.bottom>v-16)){
    const pos=rect.top+window.scrollY-Math.min(v*.56,dock.height+Math.max(30,(v-dock.height)*.32));
    window.scrollTo({top:Math.max(0,pos),behavior:'instant'})
   }
  }
  lastCue=iBest
 }
}
function mount(scrollToStory,playNow=false){
 const old=b;({b,s}=currentHash());base=parse(s.get);lastCue=-1;
 if(!filtered().includes(b))byId('mission').value='';
 catalog();
 word('kicker',num(b.rank)+'  /  Apollo '+b.m+'  /  '+s.get+' GET');
 word('storyTitle',b.title);word('intro',b.lead);word('why',b.why);word('prior',b.prior);
 document.title=b.title+' · The other loops';
 buttons('chapters',b.scenes.length>1?b.scenes.map((z,i)=>{
  const a=link('','#'+z.slug);a.append(el('i','',String(i+1)),document.createTextNode(z.title));
  if(z===s)a.setAttribute('aria-current','step');return a
 }):[]);
 byId('chapters').classList.toggle('many',b.scenes.length>3);
 const nav=byId('quickChapter');nav.replaceChildren();let group=nav;
 for(const [i,z] of b.scenes.entries()){
  if(z.part&&group.label!==z.part){ group=el('optgroup');group.label=z.part;nav.append(group) }
  group.append(new Option((i+1)+' / '+b.scenes.length+'  ·  '+z.title,z.slug,false,z===s));
 }
 nav.value=s.slug;
 const here=b.scenes.indexOf(s);
 for(const [id,by] of [['backCut',-1],['nextCut',1]]){
  const btn=byId(id),to=b.scenes[here+by];
  btn.disabled=!to;btn.title=to?to.title:'';btn.onclick=()=>{if(to)location.hash=to.slug}
 }
 word('cut',s.title);word('context',s.main);word('listenNote',s.note||'');byId('listenNote').hidden=!s.note;
 sourceOptions();
 rows=s.cues.map(cue);buttons('lines',rows);
 buttons('refs',b.sources.map(x=>link(x.title+' ↗',x.url)).concat([link('Cross-checks','evidence/CROSSCHECKS.html#'+b.id)]));
 buttons('sources',s.tracks.map(record));
 const list=filtered().flatMap(z=>z.scenes),i=list.indexOf(s);
 const n=list[i+1],p=list[i-1];
 buttons('forward',[p?link('← Previous excerpt','#'+p.slug):el('span'),n?link('Next · '+n.title+' →','#'+n.slug):link('Back to the first recording','#'+list[0].slug)]);
 const [,id,at]=parts();
 const targetSlot=track(Number(id))||s.tracks[0],atSec=Number(at);
 const stereo=s.mixes.find(v=>id==='mix-'+v.left+'-'+v.right);
 const choice=stereo?id:'slot-'+targetSlot.slot;
 route(choice,Number.isFinite(atSec)?atSec:0,playNow);
 const active=byId('ranked').querySelector('[aria-current]');
 if(active&&byId('ranked').clientHeight){
  const aside=byId('catalog'),a=active.getBoundingClientRect(),r=aside.getBoundingClientRect();
  if(a.bottom>r.bottom-5||a.top<r.top+5)aside.scrollTop=Math.max(0,active.offsetTop-90);
 }
 if(scrollToStory){
  const target=old===b&&b.scenes.length>1?(byId('chapterCompact').offsetWidth?byId('chapterCompact'):byId('chapters')):byId('reading');
  const edge=target.getBoundingClientRect().top+scrollY-12;
  if(innerWidth<801||scrollY>0)window.scrollTo(0,innerWidth<801&&old!==b?0:Math.max(0,edge));
 }
}
byId('mission').addEventListener('change',()=>{
 let next=filtered();if(!next.includes(b))location.hash=next[0].scenes[0].slug;else mount(false)
});
byId('jump').addEventListener('change',e=>{location.hash=e.target.value});
byId('quickChapter').onchange=e=>{location.hash=e.target.value};
document.querySelector('.skip').onclick=e=>{e.preventDefault();byId('reading').focus();byId('reading').scrollIntoView()};
slot.onchange=()=>change(slot.value);
only.onchange=()=>{lastCue=-1;paint(false)};
byId('openGuide').onclick=()=>byId('guide').showModal();
byId('guide').addEventListener('click',e=>{if(e.target===byId('guide')){
 const r=e.target.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)e.target.close()
}});
let animation;
function refresh(){paint(true);if(!player.paused&&!player.ended)animation=requestAnimationFrame(refresh)}
player.addEventListener('play',()=>{cancelAnimationFrame(animation);refresh()});
player.addEventListener('pause',()=>{cancelAnimationFrame(animation);paint(false)});
player.addEventListener('seeked',()=>paint(false));
player.addEventListener('timeupdate',()=>paint(true));
player.addEventListener('ended',()=>{lastCue=-1;paint(false)});
window.addEventListener('hashchange',()=>mount(true));
word('counts',totals.stories+' findings · '+totals.scenes+' excerpts · '+parseInt(totals.hours,10)+'h screened');
let audit=byId('auditText');
audit.append(el('p','',totals.hours+' of distinct nonblank audio went through speech detection. A detector flagged approximately '+totals.speech+'. Local transcription covered '+totals.asr+' of distinct channel time. These machine passes overlap. Direct listening focused on shortlisted passages.'));
audit.append(el('p','',totals.tracks+' cleaned feeds from '+totals.wavs+' original WAV files and '+totals.mixes+' stereo comparisons. Fresh archive byte requests matched each PCM excerpt used for this edition. These are public recordings. The search notes describe what was already documented.'));
if(totals.native)audit.append(el('p','',totals.native.summary));
mount(false);



// Search only the annotated passages. A result is also a shareable player URL.
const searchBox=byId('searchBox'),query=byId('query');
const normalize=txt=>txt.toLowerCase().replace(/[‘’]/g,"'").replace(/\s+/g,' ').trim();
const index=directory.flatMap(({b,s})=>s.cues.map(c=>{
 const feed=s.tracks.find(t=>t.slot===c.s);
 const when=clock(parse(s.get)+c.a+.5);
 const label='Apollo '+b.m+' · '+when+' · '+join(feed);
 return {label,quote:c.w,keywords:normalize(c.w+' '+label),href:'#'+s.slug+'/'+c.s+'/'+Math.max(0,c.a-.35).toFixed(2)};
}));
let results=[],shown=0;
function addMatches(){
 const list=byId('matches');
 for(const item of results.slice(shown,shown+40)){
  const a=link('',item.href);
  a.append(el('span','meta',item.label),el('span','spoken',item.quote));
  a.addEventListener('click',event=>{
   if(event.metaKey||event.ctrlKey||event.shiftKey||event.altKey||event.button!==0)return;
   event.preventDefault();
   searchBox.close();
   if(location.hash!==item.href)history.pushState(null,'',item.href);
   mount(false,true);
   player.focus({preventScroll:true});
   byId('desk').scrollIntoView({block:'center'});
  });
  list.append(a);
  shown++;
 }
 byId('moreMatches').hidden=shown>=results.length;
 word('matchCount',!normalize(query.value)?'Search '+index.length.toLocaleString('en-US')+' selected lines from Apollo 11 and 13.':
  results.length?results.length.toLocaleString('en-US')+(results.length===1?' match':' matches')+' · Select a line to listen.':'No matches. Try a shorter phrase.');
}
function findLines(){
 const term=normalize(query.value);
 results=term?index.filter(item=>item.keywords.includes(term)):[];
 shown=0;buttons('matches',[]);addMatches();searchBox.scrollTop=0;
}
byId('openSearch').onclick=()=>{findLines();searchBox.showModal();query.select()};
query.addEventListener('input',findLines);
query.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.isComposing){e.preventDefault();byId('matches').firstElementChild?.click()}});
byId('moreMatches').onclick=addMatches;
