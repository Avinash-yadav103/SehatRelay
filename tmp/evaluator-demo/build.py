from pathlib import Path
import json,subprocess,re,textwrap,math,concurrent.futures

R=Path(__file__).resolve().parent
OLD=R.parent/'demo-video'
OUT=R.parents[1]/'output'/'video'
FINAL=OUT/'SehatRelay_Evaluator_Demo_Under_3_Minutes.mp4'
items=json.loads((R/'narration.json').read_text())
sources={x['id']:x for x in json.loads((OLD/'capture.json').read_text())['scenes']}
alignment=json.loads((OLD/'alignment.json').read_text())

def run(args):
    p=subprocess.run(args,cwd=R,capture_output=True,text=True,encoding='utf-8',errors='replace')
    if p.returncode:raise RuntimeError(p.stderr[-5000:])
    return p

def probe(path):return json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-show_chapters','-of','json',str(path)]).stdout)

def stamp(seconds,ass=False):
    if ass:
        n=round(seconds*100)
        return f'{n//360000}:{n//6000%60:02}:{n//100%60:02}.{n%100:02}'
    n=round(seconds*1000)
    return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'

def caption_parts(text,duration):
    parts=[]
    for sentence in re.split(r'(?<=[.!?])\s+',text):
        words=sentence.split()
        while words:
            n=min(20,len(words))
            while len(' '.join(words[:n]))>165 and n>8:n-=1
            parts.append(' '.join(words[:n]));words=words[n:]
    total=sum(len(s.split()) for s in parts)
    at=.04;result=[]
    for part in parts:
        end=min(duration+.03,at+(duration-.04)*len(part.split())/total)
        result.append((at,end,part));at=end
    return result

def render(item):
    timing=alignment[item['scene']]
    src=sources[item['scene']]
    duration=math.ceil((item['audio_duration']+.35)*30)/30
    raw_duration=timing['end']-timing['start']
    speed=min(1,(duration-.15)/raw_duration)
    subs=caption_parts(item['text'],item['audio_duration'])
    ass=['[Script Info]','ScriptType: v4.00+','PlayResX: 1600','PlayResY: 900','WrapStyle: 2','ScaledBorderAndShadow: yes',
         '[V4+ Styles]',
         'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
         'Style: Title,Segoe UI,23,&H00EAF2F6,&H00FFFFFF,&H003C3F16,&H003C3F16,-1,0,0,0,100,100,0,0,1,0,0,7,30,30,9,1',
         'Style: Label,Segoe UI,18,&H00E8CAD4,&H00FFFFFF,&H003C3F16,&H003C3F16,0,0,0,0,100,100,0,0,1,0,0,9,30,30,12,1',
         'Style: Caption,Segoe UI,26,&H00EAF2F6,&H00FFFFFF,&H003C3F16,&H003C3F16,0,0,0,0,100,100,0,0,1,0,0,2,50,50,12,1',
         '[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text',
         f'Dialogue: 1,0:00:00.00,{stamp(duration,True)},Title,,0,0,0,,{item["title"]}',
         f'Dialogue: 1,0:00:00.00,{stamp(duration,True)},Label,,0,0,0,,Synthetic demo / CareFolio']
    for start,end,text in subs:
        wrapped='\\N'.join(textwrap.wrap(text,width=106))
        ass.append(f'Dialogue: 0,{stamp(start,True)},{stamp(end,True)},Caption,,0,0,0,,{wrapped}')
    assfile=R/(item['id']+'.ass');assfile.write_text('\n'.join(ass),encoding='utf-8-sig')
    target=R/(item['id']+'.mp4')
    vf=f'[0:v]setpts={speed}*(PTS-STARTPTS),fps=30,scale=1600:780,pad=1600:900:0:44:color=0x163F3C,tpad=stop_mode=clone:stop_duration={duration},trim=duration={duration},subtitles={assfile.name},scale=1920:1080,format=yuv420p[v];[1:a]afade=t=in:d=0.025,apad,atrim=duration={duration},asetpts=PTS-STARTPTS[a]'
    run(['ffmpeg','-hide_banner','-v','error','-y','-ss',f'{timing["start"]:.3f}','-t',f'{raw_duration:.3f}','-i',src['raw'],'-i',item['audio_file'],
         '-filter_complex_threads','1','-filter_complex',vf,'-map','[v]','-map','[a]','-c:v','libx264','-threads','2',
         '-preset','veryfast','-crf','20','-profile:v','high','-c:a','aac','-b:a','160k','-ar','48000','-ac','1','-t',str(duration),str(target)])
    item['file']=str(target)
    item['duration']=float(probe(target)['format']['duration'])
    item['captions']=subs
    print('RENDERED',item['id'],round(item['duration'],2),flush=True)
    return item

with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:items=list(pool.map(render,items))
total=sum(x['duration'] for x in items)
assert total<178,f'Draft too long: {total}'
meta=[';FFMETADATA1','title=SehatRelay - Evaluator Demo Under Three Minutes','artist=CareFolio / SehatRelay',
      'comment=Edited synthetic-data demonstration. English voiceover uses Microsoft Zira. Voice input controls are shown without a live microphone test. Tara uses predefined sample fields.']
elapsed=0;srt=[];chapters=[]
for item in items:
    item['start']=elapsed
    meta.extend(['[CHAPTER]','TIMEBASE=1/1000','START='+str(round(elapsed*1000)),
                 'END='+str(round((elapsed+item['duration'])*1000)),'title='+item['title']])
    chapters.append(f'{int(elapsed//60):02}:{int(elapsed%60):02} {item["title"]}')
    for start,end,text in item['captions']:
        srt.extend([str(len(srt)//4+1),stamp(elapsed+start)+' --> '+stamp(elapsed+end),'\n'.join(textwrap.wrap(text,width=94)),''])
    elapsed+=item['duration']
concat=R/'concat.txt';concat.write_text('\n'.join("file '"+i['file'].replace('\\','/')+"'" for i in items),encoding='utf-8')
metadata=R/'metadata.txt';metadata.write_text('\n'.join(meta),encoding='utf-8')
intermediate=R/'assembled.mp4'
run(['ffmpeg','-hide_banner','-v','error','-y','-f','concat','-safe','0','-i',str(concat),'-i',str(metadata),
     '-map','0:v:0','-map','0:a:0','-map_metadata','1','-map_chapters','1','-c','copy',str(intermediate)])
measure=run(['ffmpeg','-hide_banner','-nostats','-i',str(intermediate),'-map','0:a:0','-af',
             'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-f','null','NUL'])
match=re.search(r'\{\s*"input_i"[\s\S]*?\}',measure.stderr)
assert match
stats=json.loads(match.group())
af='loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}:linear=true:print_format=summary'.format(**stats)
finish=run(['ffmpeg','-hide_banner','-nostats','-y','-i',str(intermediate),'-map','0:v:0','-map','0:a:0',
            '-map_metadata','0','-map_chapters','0','-c:v','copy','-af',af,'-c:a','aac','-b:a','192k','-ar','48000','-ac','1','-movflags','+faststart',str(FINAL)])
(R/'audio-levels.txt').write_text(finish.stderr,encoding='utf-8')
(OUT/'SehatRelay_Evaluator_Demo_Under_3_Minutes.srt').write_text('\n'.join(srt),encoding='utf-8')
(R/'chapters.txt').write_text('\n'.join(chapters),encoding='utf-8')
info=probe(FINAL)
v=next(x for x in info['streams'] if x['codec_type']=='video')
a=next(x for x in info['streams'] if x['codec_type']=='audio')
assert float(info['format']['duration'])<180
assert (v['width'],v['height'],v['codec_name'])==(1920,1080,'h264')
assert a['codec_name']=='aac'
assert abs(float(v['duration'])-float(a['duration']))<.2
assert len(info['chapters'])==16
receipt={'file':str(FINAL),'duration':float(info['format']['duration']),'bytes':int(info['format']['size']),'items':items,
         'chapters':16,'av_difference':abs(float(v['duration'])-float(a['duration']))}
(R/'validation.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
print('FINAL',receipt['file'],round(receipt['duration'],3),'seconds',receipt['bytes'],'bytes',flush=True)
