from pathlib import Path
import subprocess,json
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parent
summary=json.loads((R/'final-validation.json').read_text())
for mode,item in summary.items():
 path=Path(item['file'])
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-show_format','-of','json',str(path)]))
 streams=info['streams']
 v=next(x for x in streams if x['codec_type']=='video')
 a=next(x for x in streams if x['codec_type']=='audio')
 assert v['width']==1920 and v['height']==1080
 assert v['codec_name']=='h264' and a['codec_name']=='aac'
 assert abs(float(v['duration'])-float(a['duration']))<1
 assert int(info['format']['size'])>100000
 if mode=='short': assert float(info['format']['duration'])<180
 check=subprocess.run(['ffmpeg','-hide_banner','-v','error','-threads','2','-i',str(path),'-map','0:v:0','-map','0:a:0','-f','null','NUL'],capture_output=True,text=True)
 assert check.returncode==0 and not check.stderr.strip(),check.stderr
 chapters=item['chapters']
 choices=([0,3,6,8,9,10,12,len(chapters)-1] if mode=='short' else [0,6,14,20,26,33,39,43])
 imgs=[]
 for number,index in enumerate(choices):
  chapter=chapters[index]
  end=chapters[index+1]['start'] if index+1<len(chapters) else float(info['format']['duration'])
  when=chapter['start']+(end-chapter['start'])*.65
  shot=R/f'final-{mode}-{number}.png'
  subprocess.run(['ffmpeg','-hide_banner','-v','error','-y','-ss',f'{when:.3f}','-i',str(path),'-frames:v','1',str(shot)],check=True)
  imgs.append(Image.open(shot).convert('RGB').resize((800,450)))
 sheet=Image.new('RGB',(1600,1800),'white')
 for i,img in enumerate(imgs): sheet.paste(img,((i%2)*800,(i//2)*450))
 sheet.save(R/f'final-{mode}-review.jpg',quality=91)
 print(mode,json.dumps({'duration':info['format']['duration'],'bytes':info['format']['size'],'chapters':len(info['chapters']),'video':v['codec_name'],'audio':a['codec_name'],'decode':'passed','av_difference':round(abs(float(v['duration'])-float(a['duration'])),3)}),flush=True)
