# NIVELES.md — Diseño de niveles y convenciones de Tiled

## Convenciones de Tiled

- Tiles de **16 × 16**. Mapas en `assets/maps/*.tmx`, tilesets en `assets/tiles/`.
- Alto típico de un nivel: 17 tiles (270 px). Largo según nivel.

### Capas obligatorias

| Capa | Tipo | Uso |
| --- | --- | --- |
| `background` | Tiles | Decoración de fondo, sin colisión |
| `solid` | Tiles | Suelo y paredes sólidas |
| `platforms` | Tiles | Plataformas de un solo sentido (se atraviesan desde abajo; ↓ + salto para bajar) |
| `glitch_walls` | Tiles | Sólidas, pero se atraviesan con Clip; se dibujan parpadeando |
| `hazards` | Tiles | Pinchos y similares: 1 de daño |
| `foreground` | Tiles | Decoración delante del jugador |
| `objects` | Objetos | Entidades (ver tabla) |

### Objetos (`type` en Tiled → clase en código)

| `type` | Propiedades | Qué crea |
| --- | --- | --- |
| `player_spawn` | — | Posición inicial de Pix |
| `enemy` | `kind` (slime, bat, missing_guard…), `patrol_min`, `patrol_max` | Enemigo |
| `boss` | `kind` | Jefe y su arena |
| `npc` | `kind`, `dialog_id` | NPC con diálogo |
| `sign` | `dialog_id` | Cartel |
| `checkpoint` | — | Disquete de guardado |
| `pickup` | `kind` (heart, fragment, dev_note), `pickup_id` | Coleccionable |
| `exit` | `target` (id del siguiente nivel o escena) | Salida |
| `trigger` | `event` (ej. `unlock_clip`, `start_boss`, `crash`) | Zona que dispara un evento |
| `camera_lock` | — | Rectángulo donde la cámara se fija (arenas) |
| `moving_platform` | `path` (polilínea), `speed` | Plataforma móvil |
| `letter_key` | `letter`, `order` (0, 1, 2…) | Letra del reto "GUARDAR"; se golpea en orden |
| `chaser` | `speed`, `direction` (up, right) | Perseguidor invencible que borra plataformas (Cursor de texto) |
| `antenna` | `order` (0, 1, 2) | Antena wifi del jefe Dinosaurio; aparece una por vez |

### Medidas de diseño (derivadas de `MECANICAS.md`)

- Salto: ≈ 3 tiles de alto y ≈ 4,5 tiles de largo corriendo.
- Hueco "solo con dash": 5 a 6 tiles.
- Grosor máximo de `glitch_walls`: 3 tiles (Clip dura 0,6 s ≈ 66 px corriendo).

Los diálogos se guardan en `assets/dialog/dialogs.json` con la forma `{"dialog_id": ["línea 1", "línea 2"]}`.

## Niveles de la demo

### Nivel 1 — Pradera Real (tutorial)

- **Largo:** ~120 tiles. **Objetivo:** aprender a moverse, saltar, atacar y hacer dash.
- **Tramos:**
  1. Aldea: Aldeano Lorem explica controles. Carteles TODO.
  2. Saltos simples entre plataformas; 3 slimes.
  3. Hueco que solo se cruza con dash (cartel lo enseña).
  4. Murciélagos y primer checkpoint.
  5. Puente "sin terminar" (tiles a medias) que lleva a la salida.
- **Detalles glitch:** un árbol sin textura, nubes que se repiten mal, el cielo con un corte de color.
- **Fragmentos:** detrás de la aldea, encima de una nube, en un hueco escondido.

### Nivel 2 — Castillo Sin Terminar

- **Largo:** ~160 tiles + arena del jefe.
- **Objetivo:** desbloquear y dominar **Clip**.
- **Tramos:**
  1. Entrada del castillo con antorchas flotantes.
  2. Pared parpadeante imposible de pasar; al acercarse, `trigger: unlock_clip` muestra el tutorial ("Has descubierto un ERROR: Clip").
  3. Tres puzzles cortos con `glitch_walls`: atravesar una pared, atravesar un suelo para caer a una sala secreta, escapar de una sala sellada.
  4. Guardias Missing y segundo checkpoint.
  5. Arena del **Guardián de Prueba** (`camera_lock`).
- **Fin:** al derrotar al jefe, el borde derecho del mapa no tiene pared; al salir de los límites → `CrashScene`.

### Secuencia de crash (`CrashScene`)

1. La imagen se congela; efectos de glitch crecientes (2 s).
2. Sonido de error. Aparece una ventana falsa: "Crown Quest.exe ha dejado de funcionar" con botones "Cerrar" y "Esperar". Cualquiera de los dos sigue la secuencia.
3. La ventana del juego se sacude (si está activado) y la pantalla cae en pedazos.
4. Fondo: captura real del escritorio del jugador (o fondo falso). Pix cae desde arriba y aterriza en la barra de tareas.
5. Texto: "¿Hola, {usuario}?" → pasa a `DesktopScene`.

### Hub — Escritorio (`DesktopScene`)

- **Tamaño:** una pantalla (480 × 270), sin scroll.
- Barra de tareas = suelo. Íconos de escritorio = plataformas de 16 × 16 con etiqueta debajo.
- **Íconos activos en la demo:** "Bloc de notas" (lleva al nivel Bloc de Notas) y "Google Chrome" (bloqueado hasta terminar Bloc de Notas; luego lleva a Sin Conexión).
- Otros íconos visibles pero con candado (Word, Excel, Papelera, Spotify, WhatsApp): al interactuar muestran "Próximamente en una actualización".
- El Cursor flota cerca y apunta al ícono disponible.
- Windows Defender pasa una vez haciendo un barrido como presentación (sin daño en la demo).

### Nivel Bloc de Notas

- **Estilo:** fondo blanco, texto negro en fuente monoespaciada; las plataformas son líneas de texto.
- **Largo:** ~140 tiles, de abajo hacia arriba (scroll vertical).
- **Tramos:**
  1. Párrafos como plataformas; Letras sueltas como enemigos.
  2. Persecución: el **Cursor de texto** avanza desde abajo borrando líneas; Pix sube rápido.
  3. Zona con `glitch_walls` hechas de palabras tachadas.
  4. **Reto final:** una puerta pide una palabra. En la sala hay objetos `letter_key`; Pix debe golpearlos en orden para formar `GUARDAR` (un error reinicia la palabra). Al completarla, sale "Archivo guardado" y se abre la salida al escritorio.

### Nivel Sin Conexión (`OfflineScene`)

- **Estilo:** blanco y gris, con el texto de "No hay conexión a internet" en el fondo.
- **Parte 1 — Auto-scroll (60 s):** la cámara avanza a velocidad que aumenta de 100 a 160 px/s. Pix corre solo; el jugador salta y hace dash. Cactus y pterodáctilos.
- **Parte 2 — Ruptura:** a los 60 s aparece un tutorial "Usa tu glitch". Al usar Clip a través de un muro de cactus (tiles en la capa `glitch_walls`), el auto-scroll se detiene.
- **Parte 3 — Jefe:** arena fija con el Dinosaurio de Chrome (ver `PERSONAJES.md`).
- **Fin:** "Conexión restablecida" → `CreditsScene` con "Continuará…".

## Niveles fuera de la demo

Ver la tabla completa en `GDD.md` (Actos 1-3). Cuando la demo esté terminada, el orden sugerido es: Nivel 3 (Mazmorra Missing) → Nivel 4 (Zona de Pruebas + Rey Placeholder) → Papelera → Spotify.
