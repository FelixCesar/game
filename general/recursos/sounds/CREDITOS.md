# Sonidos del colapso

## Movimiento de Pix

`jump.wav` (0,14 s, ascenso tonal) y `dash.wav` (0,18 s, aire digital descendente): síntesis original mediante `tools/generate_movement_audio.py`, sin muestras externas, semilla 221196. PCM estéreo 22050 Hz/16 bits, pico 0,16, extremos suavizados. La física marca acciones aceptadas y `Audio` reproduce una señal por evento en niveles y escritorio, respetando el volumen de efectos. Los contactos de suelo de Pix reutilizan `land.wav` cuando la velocidad de caída supera 40 px/s; no se disparan al estar apoyado. Escucha y mezcla reales pendientes.

## Pulso de Spotify

`spotify_downbeat.wav` y `spotify_tick.wav`: síntesis original con `tools/generate_spotify_audio.py`, sin muestras externas. PCM estéreo de 22050 Hz y 16 bits; duraciones 0,18 / 0,10 s, picos 0,20 / 0,12. El reloj del nivel dispara los avisos a 96 BPM y se detiene durante pausa; no son una canción en bucle ni dependen de un servicio externo. Respetan volumen de efectos y audio desactivado. Escucha y latencia real pendientes.

El rescate subjetivo reutiliza `intro_grab.wav` como contacto de las manos de Cursor con la muñeca de Pix; se reproduce una sola vez al comenzar la frenada. Conserva su síntesis y procedencia originales del prólogo. La vista de revisión mezcla los eventos registrados del juego con ganancia de efectos 0,8; no incluye voces grabadas.

C3b añade `guardian_stamp.wav` (0,55 s, golpe grave y metal), `guardian_challenge.wav` (1,05 s, acorde menor de presentación) y `guardian_swing.wav` (0,38 s, desplazamiento de espada). Síntesis original sin muestras externas mediante `tools/generate_intro_audio.py`, PCM estéreo de 22050 Hz y 16 bits. Reutiliza ambiente/pasos del castillo y roce de armadura. El combate del Guardián utiliza ahora el tema original `guardian.wav`, descrito en los créditos de música.

C2b añade `castle_ambience.wav` (8 s, aire y resonancia tenue), `castle_gate.wav` (2,2 s, hierro en movimiento), `castle_step.wav` (0,26 s, paso sobre piedra) y `castle_signal.wav` (0,15 s, ruido digital breve). Síntesis original sin muestras externas mediante `tools/generate_intro_audio.py`, PCM estéreo de 22050 Hz y 16 bits. El ambiente usa bucle; los eventos siguen la línea temporal de la entrada y todos los canales propios se detienen al omitir o finalizar.

Inicio: `ui_move.wav` (0,065 s), `ui_confirm.wav` (0,22 s) y `ui_back.wav` (0,13 s), señales discretas originales para navegación, aceptación y regreso del menú/selector. Generadas mediante `tools/generate_startup_audio.py`, PCM estéreo de 22050 Hz y 16 bits, sin muestras externas. Respetan el volumen de efectos; la música usa su propio control.

C2 añade `lorem_meadow.wav` (8 s, aire y aves sintetizadas, estéreo en bucle) y `lorem_armor.wav` (0,24 s, roce metálico breve). Originales sin muestras externas, generados con `tools/generate_intro_audio.py`. El encuentro usa ambiente discreto y dos contactos de armadura; no incorpora voces ni una banda sonora completa.

Prólogo: `intro_room.wav`, `intro_click.wav`, `intro_grab.wav`, `intro_scrape.wav`, `intro_pull.wav`, `intro_fall.wav` e `intro_wake.wav` son originales sintetizados por `tools/generate_intro_audio.py`, sin grabaciones ni muestras externas. Ambiente, clic, agarre, roce, absorción, caída y llegada; PCM estéreo a 22050 Hz. La mezcla de revisión se exporta mediante `tools/export_prologue_preview.py`.

`crash.wav`, `error.wav` y `shatter.wav` son efectos originales sintetizados para NULL mediante `tools/generate_crash_audio.py`, sin muestras ni grabaciones externas.

P45 añade `land.wav`: golpe suave descendente de 0,20 s para el contacto con la barra de tareas, con el mismo formato PCM y envolvente. Los tres sonidos anteriores conservan su síntesis.

P48 añade `defender_scan.wav` (0,28 s) y `defender_clear.wav` (0,36 s): señales tonales originales para inicio y fin del barrido ficticio del juego. Se generan con el mismo script, sin grabaciones ni sonidos de Windows.

PCM mono, 22050 Hz, 16 bits. Duraciones: 0,48 s, 0,32 s y 0,42 s. Envolventes de entrada/salida y amplitud máxima de síntesis 0,28 para evitar recorte. Se respeta el volumen de efectos del juego. No se presentan como música final ni como sonidos del sistema operativo.

Bloc: `pickup.wav` (0,18 s, dos notas ascendentes) y `checkpoint.wav` (0,6 s, arpegio de guardado), originales sintetizados sin muestras externas mediante `tools/generate_notepad_audio.py`. PCM estéreo 22050 Hz/16 bits. También completan las llamadas ya existentes a estos sonidos en recogidas y checkpoints del juego.

La misma síntesis original completa `sword.wav` (0,14 s, barrido de aire), `hurt.wav` (0,22 s, impacto grave) y `glitch_clip.wav` (0,24 s, barrido digital entrecortado). Semilla reproducible 1411, sin muestras externas; usa las llamadas existentes del juego.

Chrome: `offline_warn.wav` (0,32 s, dos tonos de aviso), `offline_charge.wav` (0,24 s, barrido de aire) y `offline_roar.wav` (0,75 s, rugido grave sintetizado). Originales sin muestras externas, semilla 1411, `tools/generate_offline_audio.py`, PCM estéreo 22050 Hz/16 bits. Cada señal se dispara una vez al cambiar de ataque, con el volumen del juego; reconexión reutiliza `checkpoint.wav`.
