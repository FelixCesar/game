# TAREAS.md — Backlog por fases

Marca cada tarea con `[x]` al terminarla. Cada fase termina con su **criterio de aceptación**: si no se cumple, la fase no está terminada. Las fases 0 a 7 son la **DEMO**.

---

## Fase 0 — Preparación del proyecto

- [x] Crear la estructura de carpetas de `ARQUITECTURA.md`.
- [x] Crear `requirements.txt`, `.gitignore` (venv, `__pycache__`, `save.json`) y `README.md` corto.
- [x] Crear `settings.py` con resolución, escala, FPS, `DEBUG` y todas las constantes de `MECANICAS.md`.
- [x] Crear `tools/gen_placeholders.py` que genere los PNG de `ARTE_Y_AUDIO.md`.
- [x] Crear `docs/DECISIONES.md` vacío con encabezado.

**Aceptación:** `pip install -r requirements.txt` funciona y `python tools/gen_placeholders.py` llena `assets/`.

## Fase 1 — Núcleo del motor

- [x] `core/game.py`: ventana, superficie interna 480 × 270, escalado entero, reloj a 60 FPS, `dt` limitado.
- [x] `core/scene_manager.py`: pila de escenas con `push`, `pop`, `replace` y escenas transparentes.
- [x] `core/input.py`: acciones abstractas (`left`, `right`, `jump`, `attack`, `dash`, `glitch`, `next_glitch`, `prev_glitch`, `interact`, `pause`) con teclado y gamepad; estados `pressed`, `held`, `released`.
- [x] `core/assets.py`: carga con caché y fallback (si falta un archivo, devuelve un rectángulo magenta y registra un aviso).
- [x] `core/timer.py` y `core/audio.py` (música en loop, efectos, volumen; ignora archivos faltantes).
- [x] `scenes/title_scene.py`: título "NULL", opciones Jugar / Opciones / Salir.
- [x] Atajos de debug F1 (hitboxes y FPS), F2, F3, F5.

**Aceptación:** `python main.py` abre el menú, se navega con teclado, "Salir" cierra sin errores.

## Fase 2 — Pix y el nivel de pruebas

- [x] `world/tilemap.py` y `world/level_loader.py`: cargar `.tmx` con las capas y objetos de `NIVELES.md`.
- [x] Crear `assets/maps/test.tmx` simple (suelo, plataformas, un hueco, pinchos).
- [x] `entities/entity.py` y animador por frames.
- [x] `entities/player.py`: máquina de estados, movimiento con aceleración, salto variable, coyote time, buffer de salto, dash, plataformas de un sentido.
- [x] Colisiones AABB por ejes con `solid`, `platforms` y `hazards`.
- [x] `core/camera.py`: sigue a Pix con suavizado y respeta los límites del mapa.
- [x] Tests: `tests/test_player_physics.py` (salto alcanza ≈ 3 tiles, coyote time, buffer).

**Aceptación:** en `test.tmx`, Pix corre, salta, hace dash y no atraviesa paredes; `pytest` pasa.

## Fase 3 — Combate, vida y HUD

- [x] Ataque con espada (hitbox, cooldown, combo de 3).
- [x] Vida de 5 corazones, daño, retroceso, invencibilidad con parpadeo.
- [x] Muerte → pantalla "player.exe dejó de funcionar" con Reintentar / Cerrar.
- [x] Checkpoints (disquete) y reaparición al caer al vacío.
- [x] Enemigos: Slime, Murciélago, Guardia Missing.
- [x] Pickups: corazón y fragmento `</>`.
- [x] `ui/hud.py`: corazones, contador de fragmentos, espacio para barra de estabilidad y glitch equipado.
- [x] `scenes/pause_scene.py`: Continuar, Reiniciar nivel, Opciones, Salir al menú.
- [x] `core/save.py`: guardar y cargar progreso en JSON.

**Aceptación:** se puede matar enemigos, morir, reaparecer en checkpoint, pausar y guardar.

## Fase 4 — Glitches y efectos

- [x] `glitches/base_glitch.py` y barra de estabilidad (coste, regeneración, efectos bajo 25, aturdimiento en 0).
- [x] `glitches/clip.py` con la capa `glitch_walls` y el empuje fuera de sólidos.
- [x] Selector de glitch (Q/E) y mostrarlo en el HUD.
- [x] `fx/glitch_fx.py`: separación RGB, desplazamiento de líneas, ruido, todo con intensidad configurable.
- [x] `fx/screen_shake.py`, `fx/particles.py`, parpadeo de `glitch_walls`.
- [x] Opción "Reducir efectos" en el menú de opciones.
- [x] Tests: `tests/test_stability.py` y `tests/test_clip.py` (nunca queda dentro de un sólido).

**Aceptación:** con Clip equipado, Pix atraviesa `glitch_walls` y no las paredes normales; la barra baja y se regenera; `pytest` pasa.

## Fase 5 — Acto 1 de la demo

- [x] `scenes/dialog_scene.py` + `assets/dialog/dialogs.json`; NPC Aldeano Lorem y Carteles TODO.
- [x] Mapa `level1.tmx` (Pradera Real) según `NIVELES.md`, con 3 fragmentos.
- [x] Mapa `level2.tmx` (Castillo) con el `trigger: unlock_clip`, los 3 puzzles y la arena.
- [x] Antorchas flotantes.
- [x] `bosses/boss_base.py` (barra de vida con nombre, fases, pantalla de derrota).
- [x] Jefe Guardián de Prueba con sus 2 fases.
- [x] Música por nivel.

**Aceptación:** se juega del menú al final del nivel 2 venciendo al Guardián; se puede completar sin usar debug.

## Fase 6 — El crash y el escritorio

- [ ] `meta/fourth_wall.py`: captura del escritorio con fallback, nombre de usuario con fallback, sacudir ventana con fallback a sacudir cámara; todo desactivable.
- [ ] `ui/fake_window.py`: ventanas estilo Windows (barra de título, botones, texto).
- [ ] `fx/transitions.py`: congelado, pantalla rota que cae, fundidos.
- [ ] `scenes/crash_scene.py` con los 5 pasos de `NIVELES.md`.
- [ ] `scenes/desktop_scene.py`: barra de tareas, íconos como plataformas, íconos bloqueados con mensaje, Cursor guía, barrido de Windows Defender.
- [ ] Pix con píxeles sueltos alrededor desde este punto.

**Aceptación:** al salir del nivel 2 se ve la secuencia de crash completa y Pix aterriza en el escritorio; el ícono de Bloc de Notas es accesible y Chrome está bloqueado.

## Fase 7 — Bloc de Notas, Sin Conexión y cierre de la demo

- [ ] Nivel Bloc de Notas: estilo de texto, scroll vertical, Letras sueltas, persecución del Cursor de texto, reto final "GUARDAR".
- [ ] Al completarlo, se desbloquea Chrome en el escritorio (guardado en `save.json`).
- [ ] `scenes/offline_scene.py`: auto-scroll de 60 s, cactus, pterodáctilos, ruptura con Clip.
- [ ] Jefe Dinosaurio de Chrome: fases, 3 antenas, barra de señal, derrota con desintegración.
- [ ] `scenes/credits_scene.py`: "Conexión restablecida. Continuará…" + créditos que suben.
- [ ] Revisión final: probar la demo completa de principio a fin 2 veces, corregir errores, revisar FPS estables.
- [ ] Actualizar `README.md` con controles y cómo ejecutar.

**Aceptación:** se cumple la "Definición de terminado" de `AGENTS.md`.

---

## Fases posteriores (después de la demo)

### Fase 8 — Resto del Acto 1
- [ ] Glitch Lag Clone y nivel 3 (Mazmorra Missing).
- [ ] Glitch Física rota y nivel 4 (Zona de Pruebas) con el Rey Placeholder.

### Fase 9 — Resto del Acto 2
- [ ] Glitches Copiar/Pegar, Ctrl + Z y Alt + Tab.
- [ ] Niveles Word, Excel, Papelera, Explorador, Spotify y WhatsApp con sus jefes.
- [ ] Windows Defender como enemigo con cuarentena.
- [ ] Interacciones curiosas del escritorio (fondo de pantalla, menú Inicio, reloj, volumen).

### Fase 10 — Acto 3 y finales
- [ ] Glitch Noclip y consola secreta.
- [ ] Niveles YouTube/pestañas y carpeta raíz con Windows Update.
- [ ] Los tres finales.

### Fase 11 — Easter eggs y pulido
- [ ] Konami Code, pantalla azul falsa, Clippy, pausa larga, contraseña `pix.exe`, notas del Dev, créditos jugables.
- [ ] Menú de opciones completo (volumen, escala, pantalla completa, controles).
