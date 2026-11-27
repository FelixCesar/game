"""Música original de Papelera: síntesis determinista, sin muestras externas."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from general.core.resources import resource_path
from array import array
from pathlib import Path
import json
import math
import numpy as np
from tools.generate_startup_audio import RATE,write


TRACKS={'recycle.wav':(84,32,.34),'recycle_boss.wav':(112,32,.42),
        'recycle_restored.wav':(80,12,.30)}


def compose(name):
    tempo,beats,peak=TRACKS[name];beat=60/tempo;frames=round(beats*beat*RATE)
    music=np.zeros((frames,2),dtype=np.float64);boss=name=='recycle_boss.wav'
    restored=name=='recycle_restored.wav';rng=np.random.default_rng(17011)

    def note(midi,start,length,gain,pan=.5,pad=False):
        duration=length*beat;t=np.arange(round(duration*RATE))/RATE
        frequency=440*2**((midi-69)/12);phase=math.tau*frequency*t
        envelope=np.minimum(1,np.minimum(t/(.18 if pad else .008),(duration-t)/(.35 if pad else .055)))
        envelope*=np.exp(-t*(.35 if pad else 2.8))
        voice=np.sin(phase)+(.12 if pad else .22)*np.sin(2*phase)+.06*np.sin(3*phase)
        voice*=envelope*gain
        indices=(round(start*beat*RATE)+np.arange(len(t)))%frames
        np.add.at(music[:,0],indices,voice*math.cos(pan*math.pi/2))
        np.add.at(music[:,1],indices,voice*math.sin(pan*math.pi/2))

    chords=((45,52,57),(41,48,53),(48,55,60),(43,50,55))
    if restored:chords=((45,52,61),(50,57,66),(45,52,61))
    motif=(76,79,83,81) if restored else (76,79,83,81,76,74,72,71)
    for bar in range(beats//4):
        chord=chords[bar%len(chords)]
        for i,midi in enumerate(chord):note(midi+12,bar*4,4.4,.025,.2+i*.3,pad=True)
        for step in range(4 if boss else 2):
            note(chord[0]-12,bar*4+step*(1 if boss else 2),.75,.095 if boss else .045)
        for step in range(8 if boss else 4):
            note(chord[step%3]+12,bar*4+step*(.5 if boss else 1),.38,.034,.25 if step%2 else .75)
        note(motif[bar%len(motif)],bar*4+.5,2.3,.065,.5)
        if boss:note(motif[bar%len(motif)]-12,bar*4+2.5,.65,.05,.6)
    if boss:
        for step in range(beats*2):
            t=np.arange(round(.16*RATE))/RATE
            kick=.1*np.sin(math.tau*(70*t-100*t*t))*np.exp(-t*32) if step%2==0 else np.zeros_like(t)
            noise=rng.uniform(-1,1,len(t));metal=np.diff(noise,prepend=noise[0])*.009*np.exp(-t*65)
            hit=(kick+metal)*np.minimum(1,t/.003)
            indices=(round(step*.5*beat*RATE)+np.arange(len(t)))%frames
            for channel in range(2):np.add.at(music[:,channel],indices,hit)
    music+=np.roll(music[:,::-1].copy(),round(.375*beat*RATE),axis=0)*.14
    if restored:
        time=np.arange(frames)/RATE
        music*=np.minimum(1,np.minimum(time/.04,(frames/RATE-time)/1.5))[:,None]
    # Una rampa de 4 ms conserva la cola circular y elimina discontinuidades numéricas en la unión.
    if not restored:
        count=round(.004*RATE);difference=music[0]-music[-1]
        music[-count:]+=np.linspace(0,1,count)[:,None]*difference
    music*=peak/np.max(np.abs(music))
    assert np.isfinite(music).all() and np.max(np.abs(music))<.5
    return music


def generate(destination):
    report={}
    for name in TRACKS:
        samples=compose(name);write(resource_path(Path('music') / name, destination),array('f',samples.astype(np.float32).tobytes()))
        report[name]={'seconds':round(len(samples)/RATE,4),'peak':round(float(np.max(np.abs(samples))),4),
                      'rms':round(float(np.sqrt(np.mean(samples**2))),4),'loop':name!='recycle_restored.wav'}
    return report


if __name__=='__main__':
    root=Path(__file__).resolve().parents[3]
    report=generate(root/'general/recursos')
    out=root/'tasks/evidence/recycle_music_metrics.json';out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
