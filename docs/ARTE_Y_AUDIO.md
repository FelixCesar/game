# ARTE_Y_AUDIO.md — Dirección visual, sprites y sonido

## Resolución y escala

- Resolución interna: **480 × 270**, escalada por enteros (×2, ×3, ×4). Sin suavizado (`pygame.transform.scale`, nunca `smoothscale`).
- Tiles de 16 × 16. Personajes principales de 16 × 16; jefes de 32 × 32 a 64 × 64.

## Paletas

**Acto 1 — Crown Quest (16 bits, colores vivos):**

| Uso | Hex |
| --- | --- |
| Cielo | `#5FCDE4` |
| Pasto | `#6ABE30` |
| Tierra | `#8F563B` |
| Piedra de castillo | `#847E87` |
| Armadura de Pix | `#306082` |
| Capa de Pix | `#AC3232` |
| Pluma / brillos | `#FBF236` |
| Contorno | `#222034` |

**Error visual (glitch):** magenta `#FF00FF`, cian `#00FFFF`, verde ácido `#00FF41`, y el rosa de textura faltante `#FF00DC` con cuadrícula negra.

**Escritorio (Acto 2):** azul de Windows `#0078D4`, barra de tareas `#202020`, ventanas blancas `#FFFFFF` con borde `#CCCCCC`, texto `#1A1A1A`.

**Sin Conexión:** fondo `#F7F7F7`, gris del dinosaurio `#535353`.

## Fuentes

- Juego retro: fuente pixel (ej. "Press Start 2P" o "m5x7", ambas gratuitas).
- Escritorio y ventanas: fuente sans normal a tamaño pequeño (ej. "Segoe UI" si está, si no la fuente por defecto de Pygame).
- Bloc de Notas: monoespaciada (ej. "Consolas" o "Courier New").

## Placeholders (obligatorio antes de tener arte)

`tools/gen_placeholders.py` debe generar en `assets/` estos PNG simples para que el juego funcione sin arte final:

| Elemento | Placeholder |
| --- | --- |
| Pix | Rectángulo azul 10 × 14 con un píxel amarillo arriba (pluma) y franjas por frame para notar la animación |
| Enemigos | Rectángulos de colores distintos con la inicial del enemigo |
| Guardia Missing | Cuadro rosa `#FF00DC` con cuadrícula negra |
| Tiles | Cuadros de 16 × 16 con borde: verde (pasto), marrón (tierra), gris (piedra), rayado (glitch_walls), rojo (hazards) |
| Íconos de escritorio | Cuadros de 16 × 16 con la letra de la app |
| Dinosaurio | Silueta gris de bloques 48 × 52 |

## Efectos visuales (en `fx/`)

| Efecto | Implementación |
| --- | --- |
| Separación RGB | Copiar canales con `surfarray`, desplazar R a la izquierda y B a la derecha 1-3 px |
| Desplazamiento de líneas | Elegir bandas horizontales al azar y moverlas en X |
| Ruido / estática | Píxeles blancos y negros aleatorios con baja opacidad |
| Pantalla rota | Dividir la superficie en polígonos que caen con gravedad |
| Screen shake | Desfase aleatorio de la cámara con decaimiento |
| Rebobinado (Ctrl + Z) | Tinte azul + líneas horizontales tipo VHS |
| Parpadeo de `glitch_walls` | Alternar entre tile normal y versión con colores invertidos cada 0.2 s |

Todos los efectos deben tener intensidad configurable y apagarse con la opción "Reducir efectos" en el menú.

## Sonido

| Sonido | Descripción | Herramienta sugerida |
| --- | --- | --- |
| `jump.wav` | Salto clásico 8 bits | jsfxr (preset "Jump") |
| `sword.wav` | Golpe de espada corto | jsfxr ("Hit") |
| `hurt.wav` | Daño | jsfxr ("Hit/Hurt") |
| `dash.wav` | Ráfaga rápida | jsfxr |
| `pickup.wav` | Fragmento recogido | jsfxr ("Pickup/Coin") |
| `glitch_clip.wav` | Estática corta | Ruido blanco + bitcrush |
| `error.wav` | Sonido de error de Windows (parodia) | Grabación propia o versión chiptune |
| `crash.wav` | Distorsión larga que se corta | Ruido + pitch descendente |
| `dino_roar.wav` | Rugido 8 bits | jsfxr con pitch bajo |
| `checkpoint.wav` | Disquete guardando | jsfxr |

## Música

| Pista | Escena | Estilo |
| --- | --- | --- |
| `title.ogg` | Menú | Chiptune heroico, con un "salto" de error al final del loop |
| `level1.ogg` | Pradera Real | Chiptune alegre |
| `level2.ogg` | Castillo | Chiptune épico que se desafina cada cierto tiempo |
| `desktop.ogg` | Escritorio | Ambiente tranquilo, tipo música de espera |
| `notepad.ogg` | Bloc de Notas | Tecleo rítmico + bajo sencillo |
| `offline.ogg` | Sin Conexión | Chiptune rápido en tono menor |
| `boss.ogg` | Jefes | Chiptune intenso |

Herramienta sugerida: BeepBox. Mientras no exista una pista, `audio.py` debe ignorar el archivo faltante sin errores.

## Licencias

Proyecto académico sin fines comerciales. Las marcas y personajes reales (Windows, Chrome, Spotify, WhatsApp, etc.) se usan solo como parodia y pertenecen a sus dueños. Si se usan recursos de terceros (fuentes, sonidos), anotar autor y licencia en `assets/CREDITOS.md`.
