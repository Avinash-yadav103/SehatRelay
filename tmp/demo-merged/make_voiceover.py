from pathlib import Path
import json,wave
import win32com.client

R=Path(__file__).resolve().parent
guides=json.loads((R/'guides.json').read_text())
speaker=win32com.client.Dispatch('SAPI.SpVoice')
voices=speaker.GetVoices()
speaker.Voice=next(voices.Item(i) for i in range(voices.Count) if 'Zira' in voices.Item(i).GetDescription())
speaker.Rate=1
speaker.Volume=100
for guide in guides:
    target=R/(guide['id']+'.wav')
    stream=win32com.client.Dispatch('SAPI.SpFileStream')
    stream.Format.Type=22
    stream.Open(str(target),3)
    speaker.AudioOutputStream=stream
    speaker.Speak(guide['text'])
    stream.Close()
    with wave.open(str(target)) as audio:
        guide['audio_duration']=audio.getnframes()/audio.getframerate()
    guide['audio_file']=str(target)
    print(guide['id'],round(guide['audio_duration'],2),flush=True)
(R/'guides-ready.json').write_text(json.dumps(guides,indent=2),encoding='utf-8')
