from pathlib import Path
import json, subprocess, re, textwrap, math, hashlib, concurrent.futures

R=Path(__file__).resolve().parent
OUT=R.parents[1]/'output'/'video'
OUT.mkdir(parents=True,exist_ok=True)
for sub in ['render','ass']: (R/sub).mkdir(exist_ok=True)
scenes=json.loads((R/'capture.json').read_text())['scenes']
audio=json.loads((R/'narration.json').read_text())
alignment=json.loads((R/'alignment.json').read_text())
for scene in scenes:
 if scene['id'] in ['38-verification','41-submitted']:
  scene['short']=scene['full']
  audio[scene['id']+'-short']=audio[scene['id']+'-full']
assert len(scenes)==48, f'Only {len(scenes)} scenes captured'

def run(args):
 result=subprocess.run(args,cwd=R,capture_output=True,text=True,encoding='utf-8',errors='replace')
 if result.returncode:
  raise RuntimeError(result.stderr[-4500:])
 return result.stdout

def timestamp(sec,ass=False):
 if ass:
  cent=round(sec*100); h=cent//360000; m=cent//6000%60; s=cent//100%60; cs=cent%100
  return f'{h}:{m:02}:{s:02}.{cs:02}'
 ms=round(sec*1000); h=ms//3600000; m=ms//60000%60; s=ms//1000%60
 return f'{h:02}:{m:02}:{s:02},{ms%1000:03}'

def chunks(text):
 out=[]
 for sentence in re.split(r'(?<=[.!?])\s+',text):
  words=sentence.split()
  while words:
   count=min(20,len(words))
   while len(' '.join(words[:count]))>165 and count>8: count-=1
   out.append(' '.join(words[:count])); words=words[count:]
 return out

def ass_escape(text): return text.replace('\\','\\\\').replace('{','\\{').replace('}','\\}')

def render_scene(scene,mode):
 key=scene['id']+'-'+mode
 a=audio[key]
 # Each clip ends with a brief pause. Longer interactions are sped up only enough to fit the narration.
 duration=math.ceil((a['duration']+0.45)*30)/30
 timing=alignment[scene['id']]
 raw_dur=timing['end']-timing['start']
 factor=min(1,(duration-0.25)/raw_dur)
 captions=chunks(a['text'])
 total_words=sum(len(x.split()) for x in captions)
 caption_items=[]
 t=0.07
 ass=['[Script Info]','ScriptType: v4.00+','PlayResX: 1600','PlayResY: 900','WrapStyle: 2','ScaledBorderAndShadow: yes',
 '[V4+ Styles]',
 'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
 'Style: Title,Segoe UI,23,&H00EAF2F6,&H00FFFFFF,&H003C3F16,&H003C3F16,-1,0,0,0,100,100,0,0,1,0,0,7,30,30,9,1',
 'Style: Label,Segoe UI,18,&H00E8CAD4,&H00FFFFFF,&H003C3F16,&H003C3F16,0,0,0,0,100,100,0,0,1,0,0,9,30,30,12,1',
 'Style: Caption,Segoe UI,26,&H00EAF2F6,&H00FFFFFF,&H003C3F16,&H003C3F16,0,0,0,0,100,100,0,0,1,0,0,2,50,50,12,1',
 '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
 end=timestamp(duration,True)
 label='Built-in sample UI' if 3<=int(scene['id'][:2])<=32 else 'Synthetic data / Local demo'
 ass.append(f'Dialogue: 1,0:00:00.00,{end},Title,,0,0,0,,{ass_escape(scene["title"])}')
 ass.append(f'Dialogue: 1,0:00:00.00,{end},Label,,0,0,0,,{label}')
 for text in captions:
  span=(a['duration']-0.1)*len(text.split())/total_words
  end_t=min(a['duration']+0.1,t+span)
  wrapped='\\N'.join(textwrap.wrap(ass_escape(text),width=106))
  ass.append(f'Dialogue: 0,{timestamp(t,True)},{timestamp(end_t,True)},Caption,,0,0,0,,{wrapped}')
  caption_items.append((t,end_t,text)); t=end_t
 assfile=R/'ass'/f'{key}.ass'
 assfile.write_text('\n'.join(ass),encoding='utf-8-sig')
 target=R/'render'/f'{key}.mp4'
 sig=hashlib.sha256((json.dumps(scene)+json.dumps(a)+json.dumps(timing)+str(duration)+'v5').encode()).hexdigest()
 sigfile=target.with_suffix('.sha256')
 if not (target.exists() and sigfile.exists() and sigfile.read_text()==sig):
  filt=f'[0:v]setpts={factor}*(PTS-STARTPTS),fps=30,scale=1600:780,pad=1600:900:0:44:color=0x163F3C,tpad=stop_mode=clone:stop_duration={duration},trim=duration={duration},subtitles=ass/{key}.ass,scale=1920:1080,format=yuv420p[v];[1:a]apad,atrim=duration={duration},asetpts=PTS-STARTPTS[a]'
  run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',f'{timing["start"]:.3f}','-t',f'{raw_dur:.3f}','-i',scene['raw'],'-i',a['file'],
       '-filter_complex',filt,'-map','[v]','-map','[a]','-c:v','libx264','-threads','2','-preset','veryfast','-crf','21','-profile:v','high',
       '-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart','-t',str(duration),str(target)])
  sigfile.write_text(sig)
 print('RENDERED',key,round(duration,2),flush=True)
 return {'scene':scene,'mode':mode,'file':str(target),'duration':duration,'captions':caption_items}

jobs=[(scene,mode) for mode in ['short','full'] for scene in scenes if scene[mode]]
results={}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 futures=[pool.submit(render_scene,*args) for args in jobs]
 for future in concurrent.futures.as_completed(futures):
  r=future.result(); results[(r['scene']['id'],r['mode'])]=r

summary={}
for mode,filename in [('short','SehatRelay_Submission_Demo'),('full','CareFolio_Full_Application_Walkthrough')]:
 selected=[results[(scene['id'],mode)] for scene in scenes if (scene['id'],mode) in results]
 concat=R/f'{mode}-concat.txt'
 concat.write_text('\n'.join("file '"+x['file'].replace('\\','/')+"'" for x in selected),encoding='utf-8')
 target=OUT/(filename+'.mp4')
 metadata=R/(mode+'-metadata.txt')
 meta=[';FFMETADATA1','title='+filename.replace('_',' '),'artist=CareFolio / SehatRelay',
       'comment=Edited local screen capture using synthetic and built-in sample data. English narration uses Microsoft Zira. Some screen states are held for readability.']
 chapter_start=0
 for item in selected:
  meta.extend(['[CHAPTER]','TIMEBASE=1/1000','START='+str(round(chapter_start*1000)),
               'END='+str(round((chapter_start+item['duration'])*1000)),'title='+item['scene']['title']])
  chapter_start+=item['duration']
 metadata.write_text('\n'.join(meta),encoding='utf-8')
 run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(concat),'-i',str(metadata),
      '-map','0','-map_metadata','1','-map_chapters','1','-c','copy','-movflags','+faststart',str(target)])
 elapsed=0; srt=[]; chapters=[]
 for item in selected:
  chapters.append({'start':elapsed,'title':item['scene']['title']})
  for start,end,text in item['captions']:
   srt.extend([str(len(srt)//4+1),timestamp(elapsed+start)+' --> '+timestamp(elapsed+end),'\n'.join(textwrap.wrap(text,width=94)),''])
  elapsed+=item['duration']
 (OUT/(filename+'.srt')).write_text('\n'.join(srt),encoding='utf-8')
 chaptertext='\n'.join(f'{int(x["start"]//60):02}:{int(x["start"]%60):02} {x["title"]}' for x in chapters)
 (R/(filename+'-chapters.txt')).write_text(chaptertext,encoding='utf-8')
 info=json.loads(run(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,width,height','-of','json',str(target)]))
 if mode=='short': assert float(info['format']['duration'])<180
 assert any(x.get('codec_name')=='h264' and x.get('width')==1920 and x.get('height')==1080 for x in info['streams'])
 assert any(x.get('codec_name')=='aac' for x in info['streams'])
 summary[mode]={'file':str(target),'info':info,'chapters':chapters}
 print('FINAL',mode,info['format'],flush=True)
(R/'final-validation.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
