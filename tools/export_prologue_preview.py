"""Exporta una revisión local del prólogo con imagen y sonido sincronizados."""
import argparse
from array import array
import os
from pathlib import Path
import sys
import tempfile
import wave

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from general.core.resources import resource_path, resource_file
FOTOGRAMAS_SEGUNDO, WIDTH, HEIGHT, PER_STRIP = 10, 640, 360, 12


def mix_audio(sounds_dir, target):
    from niveles._00_inicio.cinematicas.opening_scene import CUES, DURATION, EMPTY_ROOM
    rate = 22050
    total = round(DURATION*rate)
    mixed = array('f',[0])*(total*2)
    def read(name):
        with wave.open(str(resource_file(sounds_dir, name)),'rb') as source:
            assert (source.getnchannels(),source.getsampwidth(),source.getframerate()) == (2,2,rate)
            samples = array('h',source.readframes(source.getnframes()))
            if sys.byteorder != 'little':
                samples.byteswap()
            return samples
    room = read('intro_room.wav')
    for frame in range(round(EMPTY_ROOM*rate)):
        gain = .8*min(1,max(0,(EMPTY_ROOM-frame/rate)/.3))
        for channel in range(2):
            mixed[frame*2+channel] += room[(frame*2+channel)%len(room)]*gain
    for at, name in CUES:
        offset = round(at*rate)*2
        for index,value in enumerate(read(name)):
            if offset+index < len(mixed):
                mixed[offset+index] += value*.8
    peak = max(map(abs,mixed))/32767
    assert peak < .95, 'La mezcla necesita más margen de volumen'
    samples = array('h',(round(value) for value in mixed))
    if sys.byteorder != 'little':
        samples.byteswap()
    with wave.open(str(target),'wb') as output:
        output.setparams((2,2,rate,0,'NONE','not compressed'))
        output.writeframes(samples.tobytes())
    return peak


def export(target, character='mujer', reduced=False):
    os.environ.setdefault('SDL_VIDEODRIVER','dummy')
    os.environ.setdefault('SDL_AUDIODRIVER','dummy')
    import pygame
    from PIL import Image, ImageSequence
    from general.core.game import Game
    from general.scenes.level_scene import LevelScene
    from niveles._00_inicio.cinematicas.opening_scene import OpeningScene, DURATION
    target.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='null_preview_') as temporary:
        previous = os.environ.get('NULL_SAVE_DIR')
        os.environ['NULL_SAVE_DIR'] = temporary
        try:
            game = Game()
            game.audio.enabled = False
            game.save['character'] = character
            game.save['options']['reduce_effects'] = reduced
            opening = OpeningScene(game,LevelScene(game,'level1'))
            surface = pygame.Surface((WIDTH,HEIGHT))
            frames = []
            count = round(DURATION*FOTOGRAMAS_SEGUNDO)
            for index in range(count):
                if index:
                    opening.update(1/FOTOGRAMAS_SEGUNDO)
                opening.time = index/FOTOGRAMAS_SEGUNDO
                opening.draw_presentation(surface)
                frame = Image.frombytes('RGB',surface.get_size(),pygame.image.tobytes(surface,'RGB'))
                if index%PER_STRIP == 0:
                    strip = Image.new('RGB',(WIDTH*PER_STRIP,HEIGHT))
                strip.paste(frame,((index%PER_STRIP)*WIDTH,0))
                frames.append(frame.convert('P',palette=Image.Palette.ADAPTIVE,colors=192))
                if index%PER_STRIP == PER_STRIP-1 or index == count-1:
                    strip.save(target/f'strip_{index//PER_STRIP:02}.png')
            frames[0].save(target/'preview.gif',save_all=True,append_images=frames[1:],duration=100,loop=0,disposal=2)
            with Image.open(target/'preview.gif') as preview:
                assert sum(frame.info.get('duration',0) for frame in ImageSequence.Iterator(preview)) == DURATION*1000
        finally:
            pygame.quit()
            if previous is None:
                os.environ.pop('NULL_SAVE_DIR',None)
            else:
                os.environ['NULL_SAVE_DIR'] = previous
    peak = mix_audio(resource_path('sounds'),target/'mezcla.wav')
    strips = (count+PER_STRIP-1)//PER_STRIP
    write_player(target, count, strips)
    print(f'Vista previa: {target / "index.html"}; pico de mezcla {peak:.3f}')


def write_player(target, count, strips, fps=10, title='Prólogo'):
    html = '''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>NULL — revisión del prólogo</title><style>
body{margin:0;background:#080e1b;color:#fff1cc;font:16px system-ui;display:grid;justify-items:center;gap:16px;padding:24px}
h1{font-size:22px;margin:0}canvas{width:min(100%,1100px);height:auto;background:#000;image-rendering:pixelated;border:1px solid #365369}
button{background:#63eced;color:#09101e;border:0;padding:12px 24px;font:inherit;cursor:pointer}button:disabled{opacity:.5}audio{width:min(100%,700px)}p{margin:0;color:#adc7d6}
</style><h1>NULL · Prólogo</h1><canvas id="film" width="640" height="360"></canvas>
<button id="play" disabled>Preparando la vista previa…</button><audio id="sound" controls preload="auto" src="mezcla.wav"></audio>
<p id="status">Vista previa con sonido sincronizado. Usa los controles para pausar o volver a un plano.</p>
<script>
const canvas=document.getElementById('film'),ctx=canvas.getContext('2d'),audio=document.getElementById('sound'),button=document.getElementById('play');
ctx.imageSmoothingEnabled=false;let images=[],last=-1;
function draw(frame){if(!images.length)return;frame=Math.max(0,Math.min(FRAMES-1,frame));if(frame===last)return;last=frame;ctx.drawImage(images[Math.floor(frame/12)],(frame%12)*640,0,640,360,0,0,640,360)}
function tick(){draw(Math.floor(audio.currentTime*10));if(!audio.paused&&!audio.ended)requestAnimationFrame(tick)}
Promise.all(Array.from({length:STRIPS},(_,i)=>new Promise((resolve,reject)=>{const image=new Image();image.onload=()=>resolve(image);image.onerror=reject;image.src=`strip_${String(i).padStart(2,'0')}.png`})) )
.then(loaded=>{images=loaded;draw(audio.paused?5:Math.floor(audio.currentTime*10));button.disabled=false;button.textContent='Reproducir con sonido'})
.catch(()=>{document.getElementById('status').textContent='No se pudieron abrir los fotogramas. Conserva los archivos junto a esta página.'});
button.onclick=()=>{if(audio.ended)audio.currentTime=0;audio.play().catch(()=>{document.getElementById('status').textContent='Pulsa reproducir en el control de audio.'})};
audio.onplay=tick;audio.onseeked=()=>draw(Math.floor(audio.currentTime*10));audio.onended=()=>{draw(FRAMES-1);button.textContent='Volver a reproducir'};
</script></html>'''.replace('FRAMES',str(count)).replace('STRIPS',str(strips))
    html = html.replace('currentTime*10', f'currentTime*{fps}').replace('Prólogo', title)
    html = html.replace('revisión del prólogo', f'revisión · {title}')
    (target/'index.html').write_text(html,encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=ROOT/'tasks/evidence/prologo/pulido_player')
    parser.add_argument('--character',choices=('hombre','mujer'),default='mujer')
    parser.add_argument('--reduced',action='store_true')
    args = parser.parse_args()
    export(args.output,args.character,args.reduced)
