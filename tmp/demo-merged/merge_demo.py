from pathlib import Path
import subprocess,json,math,re,textwrap,concurrent.futures

R=Path(__file__).resolve().parent
OLD=R.parent/'demo-video'
OUT=R.parents[1]/'output'/'video'
FINAL=OUT/'CareFolio_Complete_Guided_Demo.mp4'
guides=json.loads((R/'guides-ready.json').read_text())
scenes=json.loads((OLD/'capture.json').read_text())['scenes']
narration=json.loads((OLD/'narration.json').read_text())

def run(args):
    result=subprocess.run(args,cwd=R,capture_output=True,text=True,encoding='utf-8',errors='replace')
    if result.returncode: raise RuntimeError(result.stderr[-5000:])
    return result

def probe(path):
    return json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]).stdout)

def stamp(seconds,ass=False):
    if ass:
        n=round(seconds*100)
        return f'{n//360000}:{n//6000%60:02}:{n//100%60:02}.{n%100:02}'
    n=round(seconds*1000)
    return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'

def captions(text,duration):
    parts=[]
    for sentence in re.split(r'(?<=[.!?])\s+',text):
        words=sentence.split()
        while words:
            count=min(20,len(words))
            while len(' '.join(words[:count]))>165 and count>8: count-=1
            parts.append(' '.join(words[:count]));words=words[count:]
    count=sum(len(p.split()) for p in parts)
    at=.07;out=[]
    for p in parts:
        end=min(duration+.1,at+(duration-.1)*len(p.split())/count)
        out.append((at,end,p));at=end
    return out

def guide_clip(g):
    duration=math.ceil((g['audio_duration']+.45)*30)/30
    ass=['[Script Info]','ScriptType: v4.00+','PlayResX: 1600','PlayResY: 900','WrapStyle: 2',
         '[V4+ Styles]',
         'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
         'Style: Title,Segoe UI,23,&H00EAF2F6,&H00FFFFFF,&H003C3F16,&H003C3F16,-1,0,0,0,100,100,0,0,1,0,0,7,30,30,9,1',
         'Style: Label,Segoe UI,18,&H00E8CAD4,&H00FFFFFF,&H003C3F16,&H003C3F16,0,0,0,0,100,100,0,0,1,0,0,9,30,30,12,1',
         'Style: Caption,Segoe UI,26,&H00EAF2F6,&H00FFFFFF,&H003C3F16,&H003C3F16,0,0,0,0,100,100,0,0,1,0,0,2,50,50,12,1',
         '[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text',
         f'Dialogue: 1,0:00:00.00,{stamp(duration,True)},Title,,0,0,0,,{g["title"]}',
         f'Dialogue: 1,0:00:00.00,{stamp(duration,True)},Label,,0,0,0,,Guide / English voiceover']
    for start,end,text in captions(g['text'],g['audio_duration']):
        wrapped='\\N'.join(textwrap.wrap(text,width=106))
        ass.append(f'Dialogue: 0,{stamp(start,True)},{stamp(end,True)},Caption,,0,0,0,,{wrapped}')
    assfile=R/(g['id']+'.ass');assfile.write_text('\n'.join(ass),encoding='utf-8-sig')
    target=R/(g['id']+'.mp4')
    filt=f'[0:v]scale=1600:780,pad=1600:900:0:44:color=0x163F3C,subtitles={assfile.name},scale=1920:1080,format=yuv420p[v];[1:a]afade=t=in:d=0.04,afade=t=out:st={g["audio_duration"]-.08}:d=0.08,apad,atrim=duration={duration},asetpts=PTS-STARTPTS[a]'
    run(['ffmpeg','-hide_banner','-v','error','-y','-loop','1','-framerate','30','-i',str(OLD/'frames'/(g['frame']+'.png')),
         '-i',g['audio_file'],'-filter_complex_threads','1','-filter_complex',filt,'-map','[v]','-map','[a]',
         '-c:v','libx264','-threads','2','-preset','veryfast','-crf','21','-profile:v','high','-c:a','aac','-b:a','160k',
         '-ar','48000','-ac','1','-movflags','+faststart','-t',str(duration),str(target)])
    print('GUIDE',g['id'],round(duration,2),flush=True)
    return {'file':str(target),'title':g['title'],'text':g['text'],'audio_duration':g['audio_duration'],'part':'full'}

with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    guide_items=dict(zip([g['before'] for g in guides],pool.map(guide_clip,guides)))

def scene_item(s,mode):
    key=s['id']+'-'+mode
    # These two overview scenes use their detailed narration in the original submission cut.
    if key not in narration and mode=='short': key=s['id']+'-full'
    n=narration[key]
    return {'file':str(OLD/'render'/(s['id']+'-'+mode+'.mp4')),'title':s['title'],
            'text':n['text'],'audio_duration':n['duration'],'part':mode}

items=[]
for s in scenes:
    if (s['short'] or s['id'] in ['38-verification','41-submitted']) and s['id']!='48-close':
        items.append(scene_item(s,'short'))
for s in scenes:
    if s['id'] in ['01-home','02-roles']: continue
    if s['id'] in guide_items:items.append(guide_items[s['id']])
    items.append(scene_item(s,'full'))

meta=[';FFMETADATA1','title=CareFolio and SehatRelay - Complete Guided Demo','artist=CareFolio / SehatRelay',
      'comment=Overview followed by the detailed application tour. English narration uses Microsoft Zira. Synthetic and built-in sample data. Screen states are sometimes held for explanation.']
srt=[];chapter_lines=[];elapsed=0;overview_end=0
for i,item in enumerate(items):
    info=probe(item['file'])
    item['duration']=float(info['format']['duration'])
    item['start']=elapsed
    title=('Overview: ' if item['part']=='short' else '')+item['title']
    meta.extend(['[CHAPTER]','TIMEBASE=1/1000','START='+str(round(elapsed*1000)),
                 'END='+str(round((elapsed+item['duration'])*1000)),'title='+title])
    chapter_lines.append(f'{int(elapsed//60):02}:{int(elapsed%60):02} {title}')
    for start,end,text in captions(item['text'],item['audio_duration']):
        srt.extend([str(len(srt)//4+1),stamp(elapsed+start)+' --> '+stamp(elapsed+end),
                    '\n'.join(textwrap.wrap(text,width=94)),''])
    elapsed+=item['duration']
    if item['part']=='short': overview_end=elapsed

concat=R/'concat.txt'
concat.write_text('\n'.join("file '"+i['file'].replace('\\','/')+"'" for i in items),encoding='utf-8')
metadata=R/'chapters.ffmetadata';metadata.write_text('\n'.join(meta),encoding='utf-8')
intermediate=R/'combined-before-audio.mp4'
run(['ffmpeg','-hide_banner','-v','error','-y','-f','concat','-safe','0','-i',str(concat),'-i',str(metadata),
     '-map','0:v:0','-map','0:a:0','-map_metadata','1','-map_chapters','1','-c','copy',str(intermediate)])
print('COMBINED',len(items),'chapters',round(elapsed,2),'seconds',flush=True)

# Measure loudness, then normalize speech without re-encoding the recorded video.
measure=run(['ffmpeg','-hide_banner','-nostats','-i',str(intermediate),'-map','0:a:0',
             '-af','loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-f','null','NUL'])
match=re.search(r'\{\s*"input_i"[\s\S]*?\}',measure.stderr)
assert match,measure.stderr[-2500:]
stats=json.loads(match.group())
filt='loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}:linear=true:print_format=summary'.format(**stats)
render=run(['ffmpeg','-hide_banner','-nostats','-y','-i',str(intermediate),'-map','0:v:0','-map','0:a:0',
            '-map_metadata','0','-map_chapters','0','-c:v','copy','-af',filt,'-c:a','aac','-b:a','192k','-ar','48000','-ac','1',
            '-movflags','+faststart',str(FINAL)])
(R/'audio-normalization.txt').write_text(render.stderr,encoding='utf-8')
(OUT/'CareFolio_Complete_Guided_Demo.srt').write_text('\n'.join(srt),encoding='utf-8')
(OUT/'CareFolio_Complete_Guided_Demo_Chapters.txt').write_text('\n'.join(chapter_lines),encoding='utf-8')
final=probe(FINAL)
receipt={'file':str(FINAL),'duration':float(final['format']['duration']),'bytes':int(final['format']['size']),
         'chapters':len(items),'overview_end':overview_end,'speech_normalization':stats,'items':items}
(R/'merged-validation.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
print('FINAL',str(FINAL),round(receipt['duration'],2),receipt['bytes'],flush=True)
