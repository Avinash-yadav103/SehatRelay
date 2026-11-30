from pathlib import Path
import subprocess,json
from PIL import Image
R=Path(__file__).resolve().parent
data=json.loads((R/'validation.json').read_text())
path=Path(data['file'])
assert data['duration']<180
p=subprocess.run(['ffmpeg','-hide_banner','-v','error','-threads','2','-i',str(path),'-map','0:v:0','-map','0:a:0','-f','null','NUL'],capture_output=True,text=True)
assert p.returncode==0 and not p.stderr.strip(),p.stderr
sheet=Image.new('RGB',(1600,1800),'#163F3C')
for i,index in enumerate([0,2,3,6,7,9,13,14]):
    item=data['items'][index]
    at=item['start']+item['duration']*.65
    shot=R/f'check-{i}.png'
    subprocess.run(['ffmpeg','-hide_banner','-v','error','-y','-ss',f'{at:.3f}','-i',str(path),'-frames:v','1',str(shot)],check=True)
    image=Image.open(shot).convert('RGB').resize((800,450))
    sheet.paste(image,((i%2)*800,(i//2)*450))
sheet.save(R/'review.jpg',quality=92)
data['decode_check']='passed'
(R/'validation.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
print(json.dumps({'duration':data['duration'],'under_three_minutes':True,'decode':'passed','av_difference':data['av_difference'],'bytes':data['bytes']}),flush=True)
