"""Partitura original a 96 BPM: exploración, DJ y resolución, sin muestras externas."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from general.core.resources import resource_path
from array import array
from pathlib import Path
import json
import numpy as np
from tools.generate_startup_audio import RATE,write

BEAT=60/96
BEATS=32
TRACKS={'spotify_explore.wav':.32,'spotify_boss.wav':.40,'spotify_restored.wav':.30}


def compose(name):
    victory=name=='spotify_restored.wav';boss=name=='spotify_boss.wav'
    duration=9 if victory else BEATS*BEAT;frames=round(duration*RATE)
    music=np.zeros((frames,2));rng=np.random.default_rng(181196)
    chords=((45,52,60),(41,48,57),(48,55,64),(43,50,59))
    if victory:chords=((45,52,61),(50,57,66),(45,52,61))
    melody=((76,79,83,81),(72,76,79,76),(79,83,84,83),(74,78,81,79))

    def note(midi,start,length,gain,pan=.5,soft=False):
        start=round(start*RATE);count=min(round(length*RATE),frames-start)
        if count<=0:return
        t=np.arange(count)/RATE;frequency=440*2**((midi-69)/12)
        envelope=np.minimum(1,np.minimum(t/(.08 if soft else .006),(count/RATE-t)/.045))
        envelope*=np.exp(-t*(1 if soft else 3.3))
        phase=2*np.pi*frequency*t
        voice=(np.sin(phase)+.18*np.sin(2*phase)+.07*np.sin(3*phase))*envelope*gain
        music[start:start+count,0]+=voice*np.cos(pan*np.pi/2)
        music[start:start+count,1]+=voice*np.sin(pan*np.pi/2)

    for beat in range(12 if victory else BEATS):
        chord=chords[(beat//4)%len(chords)];start=beat*BEAT
        for i,midi in enumerate(chord):note(midi+12,start,.90*BEAT,.025,.2+i*.3,soft=True)
        note(chord[0]-12,start,.72*BEAT,.09 if boss else .05)
        for j in range(4 if boss else 2):
            step=.25 if boss else .5
            note(chord[(beat+j)%3]+12,start+j*step*BEAT,step*.8*BEAT,.036,.25 if j%2 else .75)
        if boss or beat%2==0:note(melody[(beat//4)%4][beat%4],start+.1*BEAT,.68*BEAT,.055)
        if boss:
            t=np.arange(round(.18*RATE))/RATE
            hit=(.11*np.sin(2*np.pi*(70*t-100*t*t))*np.exp(-t*30)
                 +.012*rng.uniform(-1,1,len(t))*np.exp(-t*50))*np.minimum(1,t/.003)
            offset=round(start*RATE);music[offset:offset+len(t)]+=hit[:,None]
    music+=np.roll(music[:,::-1].copy(),round(.125*BEAT*RATE),axis=0)*.13
    if victory:
        for midi in (57,61,64,69):note(midi,7.5,1.5,.055,soft=True)
        t=np.arange(frames)/RATE
        music*=np.minimum(1,np.minimum(t/.02,(duration-t)/1.2))[:,None]
        music[-1]=0
    else:
        # Cada pulso termina en cero para poder reanudar desde el reloj sin cortes fuertes.
        for beat in range(BEATS):
            left=round(beat*BEAT*RATE);right=round((beat+1)*BEAT*RATE)
            t=np.arange(right-left)/RATE
            gate=np.minimum(1,np.minimum(t/.004,(right-left-1-np.arange(right-left))/RATE/.025))
            music[left:right]*=gate[:,None]
    music*=TRACKS[name]/np.max(np.abs(music))
    assert np.isfinite(music).all() and np.max(np.abs(music))<.5
    return music


if __name__=='__main__':
    root=Path(__file__).resolve().parents[3];report={}
    for name,peak in TRACKS.items():
        samples=compose(name);write(resource_path(Path('music') / name),array('f',samples.astype(np.float32).tobytes()))
        report[name]={'seconds':len(samples)/RATE,'bpm':96,'peak':peak,'rms':float(np.sqrt(np.mean(samples**2)))}
    out=root/'tasks/evidence/spotify_music_metrics.json';out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))
