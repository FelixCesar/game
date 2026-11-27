"""Ambiente y foley del prólogo, Lorem, castillo y Guardián, sin muestras externas."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from general.core.resources import resource_path, resource_file
import math
import random
import struct
import wave
from pathlib import Path

RATE = 22050
MASTER_GAIN = 2.0
SOUNDS = (('intro_room.wav', 6.0), ('intro_click.wav', .055), ('intro_grab.wav', .3),
          ('intro_scrape.wav', .65), ('intro_pull.wav', 2.4), ('intro_fall.wav', 1.7),
          ('intro_wake.wav', 3.4), ('lorem_meadow.wav', 8.0), ('lorem_armor.wav', .24),
          ('castle_ambience.wav', 8.0), ('castle_gate.wav', 2.2),
          ('castle_step.wav', .26), ('castle_signal.wav', .15),
          ('guardian_stamp.wav', .55), ('guardian_challenge.wav', 1.05),
          ('guardian_swing.wav', .38))

def generate(destination):
    destination.mkdir(parents=True, exist_ok=True)
    for name, duration in SOUNDS:
        rng=random.Random(917)
        phase=0.0
        low=0.0
        samples=[]
        for index in range(round(RATE*duration)):
            t=index/RATE
            progress=t/duration
            noise=rng.uniform(-1,1)
            low=.94*low+.06*noise
            attack=min(1,t/.012)
            tail=max(0,1-progress)
            if name=='castle_ambience.wav':
                envelope=min(1,t/.3,(duration-t)/.3)
                left=envelope*(.014*low+.006*math.sin(math.tau*73*t))
                right=envelope*(.011*low+.004*math.sin(math.tau*97*t))
            elif name=='lorem_meadow.wav':
                envelope=min(1,t/.3,(duration-t)/.3)
                left=.018*low
                right=.014*low+.0015*noise
                for at,pan in ((1.2,.2),(3.8,.8),(6.4,.35)):
                    chirp=t-at
                    if 0<chirp<.22:
                        bird=.018*math.sin(math.tau*(1700*chirp+1100*chirp*chirp))
                        bird*=math.sin(math.pi*chirp/.22)**2
                        left+=bird*(1-pan)
                        right+=bird*pan
                left*=envelope
                right*=envelope
            elif name=='intro_room.wav':
                envelope=min(1,t/.18,(duration-t)/.18)
                rain=.065*low+.008*noise
                hum=.012*math.sin(math.tau*60*t)+.006*math.sin(math.tau*120*t)
                left=envelope*(rain+hum)
                right=envelope*(.45*rain+hum)
            else:
                if name=='guardian_swing.wav':
                    value=.13*noise*math.sin(math.pi*progress)**2*tail
                    value+=.025*math.sin(math.tau*(820*t-600*t*t))*attack*tail
                elif name=='guardian_stamp.wav':
                    value=attack*tail*(.13*math.sin(math.tau*64*t)*math.exp(-t*14)
                                      +.04*noise*math.exp(-t*32)
                                      +.045*math.sin(math.tau*560*t)*math.exp(-t*18))
                elif name=='guardian_challenge.wav':
                    chord=sum(math.sin(math.tau*freq*t) for freq in (146.83,174.61,220))/3
                    value=.09*chord*attack*tail*math.sin(math.pi*progress)**.6
                elif name=='castle_gate.wav':
                    clack=max(0,1-abs(t%.17-.012)/.012)
                    value=attack*tail*(.09*low+.05*noise*clack+.025*math.sin(math.tau*59*t))
                elif name=='castle_step.wav':
                    value=attack*tail*(.09*math.sin(math.tau*105*t)*math.exp(-t*24)
                                      +.035*noise*math.exp(-t*48))
                elif name=='castle_signal.wav':
                    value=attack*tail**2*(.045*noise+.025*math.sin(math.tau*1380*t))
                elif name=='lorem_armor.wav':
                    ring=sum(math.sin(math.tau*freq*t) for freq in (760,1190,1870))/3
                    value=attack*tail*(.045*ring*math.exp(-t*22)+.012*noise*math.exp(-t*45))
                elif name=='intro_click.wav':
                    value=(.25*noise+.12*math.sin(math.tau*850*t))*attack*tail**5
                elif name=='intro_grab.wav':
                    thump=math.sin(math.tau*95*t)*math.exp(-t*23)
                    tap=noise*max(0,1-abs(t-.075)/.018)
                    value=.20*attack*(thump+.2*tap)*tail
                elif name=='intro_scrape.wav':
                    value=attack*tail*(.12*low+.035*noise*(.4+.6*abs(math.sin(t*39))))
                elif name=='intro_pull.wav':
                    phase+=(65+260*progress**2)/RATE
                    envelope=attack*math.sin(math.pi*progress)**.7
                    value=envelope*(.07*math.sin(math.tau*phase)+.14*low+.012*noise)
                elif name=='intro_fall.wav':
                    phase+=(540-430*progress)/RATE
                    value=attack*tail*(.065*math.sin(math.tau*phase)+.03*low)
                else:
                    value=attack*math.exp(-18*t)*(.12*math.sin(math.tau*(100*t-35*t*t))+.025*noise)
                    if .1<t<.5:
                        value+=.035*math.sin(math.tau*660*(t-.1))*math.exp(-(t-.1)*16)
                    value+=.02*low*min(1,max(0,(t-.4)/.5))
                    for bird in (.8,1.5,2.35):
                        chirp=t-bird
                        if 0<chirp<.18:
                            value+=.045*math.sin(math.tau*(1400*chirp+2500*chirp*chirp))*math.sin(math.pi*chirp/.18)**2
                    value*=min(1,(duration-t)/.2)
                pan=.5+.25*progress if name in ('intro_pull.wav','intro_fall.wav') else .5
                left=value*math.cos(pan*math.pi/2)
                right=value*math.sin(pan*math.pi/2)
            samples.extend((round(32767*max(-.95,min(.95,left*MASTER_GAIN))),round(32767*max(-.95,min(.95,right*MASTER_GAIN)))))
        path = resource_file(destination, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(path),'wb') as output:
            output.setparams((2,2,RATE,0,'NONE','not compressed'))
            output.writeframes(struct.pack(f'<{len(samples)}h',*samples))

if __name__=='__main__':
    generate(resource_path('sounds'))
