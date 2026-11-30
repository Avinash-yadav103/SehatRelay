from pathlib import Path
import subprocess,json
from PIL import Image

R=Path(__file__).resolve().parent
receipt=json.loads((R/'merged-validation.json').read_text())
path=Path(receipt['file'])
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-show_format','-of','json',str(path)]))
video=next(s for s in info['streams'] if s['codec_type']=='video')
audio=next(s for s in info['streams'] if s['codec_type']=='audio')
assert (video['width'],video['height'],video['codec_name'])==(1920,1080,'h264')
assert audio['codec_name']=='aac'
assert len(info['chapters'])==66
assert abs(float(video['duration'])-float(audio['duration']))<1
assert receipt['duration']>800 and receipt['duration']<900
check=subprocess.run(['ffmpeg','-hide_banner','-v','error','-threads','2','-i',str(path),'-map','0:v:0','-map','0:a:0','-f','null','NUL'],capture_output=True,text=True)
assert check.returncode==0 and not check.stderr.strip(),check.stderr
choices=[receipt['items'][0]]+[x for x in receipt['items'] if Path(x['file']).parent==R]+[receipt['items'][-3]]
sheet=Image.new('RGB',(1600,1800),'#163F3C')
for i,item in enumerate(choices):
    shot=R/f'check-{i}.png'
    pos=item['start']+item['duration']*.60
    subprocess.run(['ffmpeg','-hide_banner','-v','error','-y','-ss',f'{pos:.3f}','-i',str(path),'-frames:v','1',str(shot)],check=True)
    image=Image.open(shot).convert('RGB').resize((800,450))
    sheet.paste(image,((i%2)*800,(i//2)*450))
sheet.save(R/'merged-review.jpg',quality=91)
receipt['decode_check']='passed'
receipt['av_difference']=abs(float(video['duration'])-float(audio['duration']))
(R/'merged-validation.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
print(json.dumps({'file':str(path),'duration':info['format']['duration'],'bytes':info['format']['size'],
                  'chapters':len(info['chapters']),'decode':'passed','av_difference':receipt['av_difference']}),flush=True)
