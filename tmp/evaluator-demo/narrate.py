from pathlib import Path
import json,wave
import win32com.client
R=Path(__file__).resolve().parent
items=json.loads((R/'storyboard.json').read_text())
speaker=win32com.client.Dispatch('SAPI.SpVoice')
voices=speaker.GetVoices()
speaker.Voice=next(voices.Item(i) for i in range(voices.Count) if 'Zira' in voices.Item(i).GetDescription())
speaker.Rate=1
speaker.Volume=100
for item in items:
    path=R/(item['id']+'.wav')
    stream=win32com.client.Dispatch('SAPI.SpFileStream')
    stream.Format.Type=22
    stream.Open(str(path),3)
    speaker.AudioOutputStream=stream
    speaker.Speak(item['text'])
    stream.Close()
    with wave.open(str(path)) as audio:
        item['audio_duration']=audio.getnframes()/audio.getframerate()
    item['audio_file']=str(path)
    print(item['id'],round(item['audio_duration'],2),flush=True)
(R/'narration.json').write_text(json.dumps(items,indent=2),encoding='utf-8')
print('Total spoken seconds',round(sum(x['audio_duration'] for x in items),2),flush=True)
