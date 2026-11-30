from pathlib import Path
import json,time,wave
import win32com.client
R=Path(__file__).resolve().parent
A=R/'audio'; A.mkdir(exist_ok=True)
voice=win32com.client.Dispatch('SAPI.SpVoice')
voices=voice.GetVoices()
voice.Voice=next(voices.Item(i) for i in range(voices.Count) if 'Zira' in voices.Item(i).GetDescription())
voice.Rate=1
voice.Volume=100
done={}
overrides=json.loads((R/'full_narration.json').read_text())
for tries in range(200):
 scenes=json.loads((R/'scenes.json').read_text(encoding='utf-8')) if (R/'scenes.json').exists() else []
 for scene in scenes:
  for mode in ['full','short']:
   key=scene['id']+'-'+mode
   text=overrides.get(scene['id'],scene[mode]) if mode=='full' else scene[mode]
   if not text or key in done: continue
   target=A/(key+'.wav')
   if mode=='full' or not target.exists() or target.stat().st_size<200:
    stream=win32com.client.Dispatch('SAPI.SpFileStream')
    stream.Format.Type=22
    stream.Open(str(target),3)
    voice.AudioOutputStream=stream
    voice.Speak(text)
    stream.Close()
   with wave.open(str(target)) as wav:
    duration=wav.getnframes()/wav.getframerate()
   done[key]={'file':str(target),'duration':duration,'text':text}
   print(key,round(duration,2),flush=True)
   (R/'narration.json').write_text(json.dumps(done,indent=2),encoding='utf-8')
 if any(x['id']=='48-close' for x in scenes): break
 if (R/'failure-current.txt').exists(): break
 time.sleep(3)
print('Narration complete',len(done),flush=True)
