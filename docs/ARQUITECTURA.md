# ARQUITECTURA.md — Estructura técnica

## Stack

| Elemento | Elección |
| --- | --- |
| Lenguaje | Python 3.11+ |
| Motor | `pygame-ce` (>= 2.4) |
| Mapas | Tiled (`.tmx`) + `pytmx` |
| Efectos de píxeles | `numpy` + `pygame.surfarray` |
| Captura del escritorio | `Pillow` (`PIL.ImageGrab`) — opcional, con fallback |
| Pruebas | `pytest` |

`requirements.txt`:

```
pygame-ce>=2.4
pytmx>=3.32
numpy>=1.26
Pillow>=10.0
pytest>=8.0
```

## Estructura de carpetas

```
null/
├── main.py                  # Punto de entrada: crea Game y llama run()
├── settings.py              # Constantes globales (resolución, física, colores, DEBUG)
├── requirements.txt
├── AGENTS.md
├── docs/                    # Toda la documentación de diseño
├── src/
│   ├── core/
│   │   ├── game.py          # Bucle principal, ventana, escalado, reloj
│   │   ├── scene_manager.py # Pila de escenas (push, pop, replace)
│   │   ├── input.py         # Mapeo de teclas/gamepad a acciones
│   │   ├── camera.py        # Cámara que sigue al jugador con límites del mapa
│   │   ├── assets.py        # Carga y caché de imágenes, sonidos y fuentes
│   │   ├── timer.py         # Temporizadores y cooldowns reutilizables
│   │   ├── save.py          # Guardado en JSON (progreso, glitches, coleccionables)
│   │   └── audio.py         # Música y efectos con volumen global
│   ├── scenes/
│   │   ├── base_scene.py    # Clase Scene (handle_event, update, draw, on_enter, on_exit)
│   │   ├── title_scene.py
│   │   ├── level_scene.py   # Escena genérica de nivel de plataformas (carga un .tmx)
│   │   ├── crash_scene.py   # Transición: juego se rompe → ventana de error → escritorio
│   │   ├── desktop_scene.py # Hub del escritorio (íconos = entradas a niveles)
│   │   ├── offline_scene.py # Nivel del dinosaurio (auto-scroll + jefe)
│   │   ├── pause_scene.py
│   │   ├── dialog_scene.py  # Superpuesta: cajas de diálogo
│   │   └── credits_scene.py
│   ├── entities/
│   │   ├── entity.py        # Clase base: rect, velocidad, sprite, animación
│   │   ├── player.py        # Pix: máquina de estados, física, ataques
│   │   ├── enemies/         # Un archivo por enemigo
│   │   ├── bosses/          # boss_base.py + un archivo por jefe
│   │   ├── npc.py
│   │   ├── projectile.py
│   │   ├── pickup.py        # Corazones, fragmentos de código
│   │   └── interactables.py # Puertas, checkpoints, salidas, triggers
│   ├── glitches/
│   │   ├── base_glitch.py   # Coste de estabilidad, duración, cooldown
│   │   ├── clip.py
│   │   ├── lag_clone.py
│   │   ├── gravity_flip.py
│   │   ├── copy_paste.py
│   │   ├── rewind.py
│   │   ├── alt_tab.py
│   │   └── noclip.py
│   ├── world/
│   │   ├── tilemap.py       # Envoltura de pytmx: capas, colisiones, objetos
│   │   └── level_loader.py  # Instancia entidades desde la capa de objetos
│   ├── fx/
│   │   ├── glitch_fx.py     # Separación RGB, desplazamiento de líneas, ruido
│   │   ├── screen_shake.py
│   │   ├── particles.py
│   │   └── transitions.py   # Fundidos, "pantalla rota", pantalla azul
│   ├── ui/
│   │   ├── hud.py           # Corazones, barra de estabilidad, glitch equipado
│   │   ├── fake_window.py   # Ventanas estilo Windows dibujadas por código
│   │   ├── menus.py
│   │   └── fonts.py
│   └── meta/
│       └── fourth_wall.py   # Captura del escritorio, nombre de usuario, sacudir ventana
├── assets/
│   ├── sprites/  tiles/  maps/  sounds/  music/  fonts/  ui/
├── tools/
│   └── gen_placeholders.py  # Genera sprites placeholder en assets/
└── tests/
```

## Bucle principal

- Resolución interna fija: **480 × 270** píxeles. Se dibuja todo en una `Surface` de ese tamaño y luego se escala (entero, sin suavizado) a la ventana. Escala por defecto ×3 (1440 × 810). Opción de pantalla completa.
- 60 FPS objetivo. `dt` en segundos, limitado a un máximo de `1/30` para evitar túneles en colisiones.
- Orden por frame: `input.update()` → `scene.handle_event()` → `scene.update(dt)` → `scene.draw(surface)` → `fx` de post-proceso → escalar → `display.flip()`.

## Escenas

`SceneManager` mantiene una pila. Solo la escena de arriba recibe input; las escenas marcadas `transparent = True` (pausa, diálogos) dejan dibujar la de abajo.

```
TitleScene → LevelScene(nivel_1) → LevelScene(nivel_2) → CrashScene
→ DesktopScene ⇄ LevelScene(notepad) ⇄ OfflineScene → CreditsScene
```

## Entidades y colisiones

- Colisiones AABB con tiles, resolviendo primero el eje X y luego el Y.
- Las capas de Tiled definen qué es sólido (ver `NIVELES.md`).
- `Entity` tiene: `rect` (hitbox), `pos` (float), `vel`, `facing`, `animator`, `alive`.
- El jugador usa una máquina de estados: `IDLE, RUN, JUMP, FALL, DASH, ATTACK, HURT, DEAD, GLITCHING`.

## Glitches

Cada glitch hereda de `BaseGlitch` con: `name`, `stability_cost`, `duration`, `cooldown`, `activate(player, level)`, `update(dt)`, `deactivate()`. El jugador tiene una lista de glitches desbloqueados y uno equipado (se cambia con `Q`/`E`).

## Guardado

`save.json` en la carpeta de datos del usuario: nivel actual, glitches desbloqueados, fragmentos recogidos, finales vistos, opciones (volumen, escala).

## Cuarta pared (`meta/fourth_wall.py`)

- `capture_desktop()`: intenta `PIL.ImageGrab.grab()`; si falla (Linux sin soporte, permisos), devuelve un fondo de escritorio falso generado por código.
- `get_username()`: `os.getlogin()` con fallback a `"Jugador"`.
- `shake_window(intensidad, duración)`: mueve la ventana con `pygame.Window` (pygame-ce). Si no es posible, sacude solo la cámara.
- Todas estas funciones deben poder desactivarse en opciones ("Efectos de cuarta pared: Sí/No").
