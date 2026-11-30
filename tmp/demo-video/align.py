from pathlib import Path
from PIL import Image, ImageChops, ImageStat
import subprocess,json
R=Path(__file__).resolve().parent
scenes=json.loads((R/'capture.json').read_text())['scenes']
alignment={}
durations={}
for s in scenes:
 raw=s['raw']
 if raw not in durations:
  durations[raw]=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',raw]))
 lo=max(0,s['end']-5)
 hi=min(s['end']+0.25,durations[raw]-.08)
 data=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-ss',f'{lo:.3f}','-t',f'{hi-lo:.3f}','-i',raw,'-vf','fps=10,scale=320:156','-f','rawvideo','-pix_fmt','rgb24','pipe:1'])
 expected=Image.open(R/'frames'/(s['id']+'.png')).convert('RGB').resize((320,156),Image.Resampling.BILINEAR)
 size=320*156*3
 scores=[]
 for i in range(len(data)//size):
  im=Image.frombytes('RGB',(320,156),data[i*size:(i+1)*size])
  score=sum(ImageStat.Stat(ImageChops.difference(im,expected)).mean)/3
  scores.append((score,lo+i/10))
 best=min(x[0] for x in scores)
 # The last matching frame lies within the recorded stable view. End before its boundary.
 match=max(t for score,t in scores if score<=best+0.65)
 aligned_end=max(.2,match-.10)
 shift=aligned_end-s['end']+.25
 aligned_start=max(0,s['start']+shift)
 alignment[s['id']]={'start':aligned_start,'end':aligned_end,'match_error':best,'shift':shift}
 print(s['id'],'shift',round(shift,2),'error',round(best,2),flush=True)
(R/'alignment.json').write_text(json.dumps(alignment,indent=2))
