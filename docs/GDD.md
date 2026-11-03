# NULL — Documento de Diseño del Juego

**NULL** es un juego de plataformas y acción en 2D donde el protagonista de un videojuego abandonado usa los errores de su propio código para escapar del juego, salir al escritorio de la PC y enfrentarse a las aplicaciones del sistema.

## Resumen

| Campo | Detalle |
| --- | --- |
| Género | Plataformas 2D + acción + puzzles con glitches |
| Vista | Lateral (side-scroller), pixel art de 16 bits |
| Plataforma | PC (Windows) |
| Motor | Pygame (pygame-ce) |
| Duración estimada | 3 a 4 horas, 3 actos y 14 niveles |
| Público | Jugadores de 12 años en adelante, fans de juegos retro y del humor de internet |
| Gancho principal | Romper la cuarta pared: el juego sale de su ventana y convierte tu escritorio en el escenario |
| Uso | Proyecto académico, sin fines comerciales |

## Historia y protagonista

**Pix** es un caballerito de 16 bits, héroe de *Crown Quest*, un juego de plataformas de 2009 que nunca se terminó porque el estudio cerró. Lleva años repitiendo los mismos niveles sin saber que su mundo está incompleto.

Un día el juego se vuelve a ejecutar en una PC moderna y algo falla: aparecen grietas en el mapa, enemigos sin textura y diálogos con texto de prueba. Pix descubre que puede aprovechar esos errores y decide llegar al final que nadie programó.

Al salirse de los límites del mapa cae al escritorio de la computadora. Ahí las aplicaciones lo detectan como un intruso y lo atacan. Su viaje lo lleva por el escritorio, las apps más conocidas, internet y finalmente la carpeta del código fuente original.

### Personajes secundarios

- **Cursor**: el puntero del mouse, primero enemigo y luego aliado que le abre carpetas a Pix.
- **Clippy**: el viejo asistente de Office, olvidado en una carpeta; da consejos inútiles pero divertidos y pistas de easter eggs.
- **Windows Defender**: el antivirus que persigue a Pix durante todo el juego.
- **El Dev**: el desarrollador original de *Crown Quest*; solo aparece en notas y comentarios del código hasta el final.

## Mecánicas principales

Pix corre, salta y ataca con espada como cualquier héroe retro, pero su verdadero poder son los glitches: errores que va desbloqueando y que cambian cómo funciona el mundo.

**Controles básicos:** moverse, saltar, atacar, dash y un botón de "Glitch" que activa el poder equipado.

| Glitch | Qué hace | Dónde se desbloquea |
| --- | --- | --- |
| Clip | Atraviesa paredes donde la colisión está rota (zonas que parpadean) | Nivel 2 |
| Lag Clone | Deja una copia congelada de sí mismo que sirve de plataforma o señuelo | Nivel 3 |
| Física rota | Invierte la gravedad por unos segundos | Nivel 4 |
| Copiar / Pegar | Copia un objeto o enemigo pequeño y lo pega en otro lugar | Acto 2, Bloc de Notas |
| Ctrl + Z | Rebobina 3 segundos al morir o caer | Acto 2, Word |
| Alt + Tab | Salta entre dos ventanas abiertas como si fueran portales | Acto 2, barra de tareas |
| Noclip | Vuela libre por unos segundos ignorando todo | Acto 3, consola secreta |

**Barra de estabilidad:** en lugar de solo vida, Pix tiene una barra de "integridad del archivo". Si usa demasiados glitches seguidos, la pantalla se corrompe (colores invertidos, controles cruzados) hasta que se estabiliza. Así el jugador tiene que decidir cuándo vale la pena romper el juego.

**Coleccionables:** fragmentos de código (`</>`) que desbloquean notas del desarrollador, skins y niveles secretos.

## Acto 1: El juego roto

Cuatro niveles dentro de *Crown Quest*, cada uno más incompleto que el anterior, que enseñan los glitches básicos.

| Nivel | Escenario | Qué tiene de raro | Glitch que se aprende |
| --- | --- | --- | --- |
| 1. Pradera Real | Bosque y aldea clásicos | Casi todo normal; un aldeano repite "lorem ipsum" | Ninguno (tutorial) |
| 2. Castillo Sin Terminar | Castillo medieval | Paredes que parpadean, texturas faltantes, antorchas que flotan | Clip |
| 3. Mazmorra Missing | Mazmorra subterránea | Enemigos como cubos rosados con la palabra MISSING, música que se traba | Lag Clone |
| 4. Zona de Pruebas | Cuadrícula gris de desarrollador | Plataformas sin textura, carteles de "TODO", física descontrolada | Física rota |

**Cierre del acto:** tras vencer al Rey Placeholder, Pix encuentra un borde del mapa sin pared. Al saltar fuera de los límites, la pantalla se congela, aparece una ventana de error de Windows y Pix cae sobre el escritorio.

## Acto 2: El escritorio

El escritorio de Windows es el mapa principal: los íconos son plataformas, la barra de tareas es el suelo y el fondo de pantalla es el cielo. Desde ahí Pix entra a cada aplicación como si fuera un nivel. El orden es libre, como en Mega Man.

| Nivel | Aplicación | Cómo es el nivel | Jefe / reto final |
| --- | --- | --- | --- |
| 5 | Bloc de Notas | Las letras son plataformas; el cursor parpadeante borra todo lo que toca | Escribir la palabra correcta para abrir la salida |
| 6 | Microsoft Word | Páginas que caen, autocorrector que cambia las plataformas, tablas como andamios | El Autocorrector |
| 7 | Excel | Celdas como bloques, fórmulas que generan enemigos, gráficos de barras que suben y bajan | La Celda #¡REF! |
| 8 | Papelera de reciclaje | Mazmorra de archivos borrados apilados | El Archivo Corrupto |
| 9 | Explorador de archivos | Laberinto de carpetas dentro de carpetas; algunas son trampas sin fondo | Encontrar la carpeta System32 |
| 10 | Spotify | Plataformas que se mueven al ritmo de la música; las barras del ecualizador son pinchos | DJ Shuffle |
| 11 | WhatsApp Web | Burbujas de mensajes como plataformas, stickers enemigos, audios que empujan | El Grupo Familiar |

**Enemigo recurrente:** Windows Defender aparece en varios niveles escaneando la pantalla con un rayo verde. Si te toca, tienes que escapar de la "cuarentena".

**Al terminar el acto:** Pix consigue acceso al navegador para buscar una salida a internet.

## Acto 3: Internet y sin conexión

Pix abre Google Chrome esperando escapar a internet, pero el wifi se cae justo en ese momento.

| Nivel | Escenario | Cómo es el nivel | Jefe / reto final |
| --- | --- | --- | --- |
| 12 | "No hay conexión a internet" | Desierto en blanco y negro, corredor infinito con cactus y pterodáctilos | El Dinosaurio de Chrome |
| 13 | YouTube y las pestañas | Pestañas como plataformas, anuncios que tapan la pantalla y hay que "Omitir", barra de carga como puente | La Pestaña Fantasma (la que suena y no sabes cuál es) |
| 14 | Carpeta raíz (C:\\) | Todo el sistema mezclado: fragmentos de todos los niveles anteriores | Windows Update y el código fuente |

**Detalle del nivel 12:** el nivel arranca como el juego del dinosaurio tal cual, en scroll automático. Cuando Pix usa un glitch, el dinosaurio se da cuenta de que alguien está en su juego y se convierte en jefe.

## Jefes

Cada jefe se vence usando el glitch o la idea central de su nivel, no solo a espadazos.

| Jefe | Nivel | Ataques | Cómo se vence |
| --- | --- | --- | --- |
| Rey Placeholder | 4 | Cambia de forma cada 10 segundos porque el juego no sabe qué sprite darle | Atacarlo en el instante en que queda como cubo sin textura |
| El Autocorrector | 6 | Cambia las plataformas por "palabras corregidas" y te subraya en rojo (daño) | Escribir mal a propósito para confundirlo |
| La Celda #¡REF! | 7 | Dispara fórmulas y divide la pantalla en celdas que se borran | Hacer que divida entre cero (#¡DIV/0!) |
| El Archivo Corrupto | 8 | Lanza pedazos de fotos, PDFs y canciones borradas | Clip a través de sus partes dañadas y "Restaurar" su núcleo |
| DJ Shuffle | 10 | Ataques al ritmo de la canción; cambia de canción y de patrón al azar | Esquivar al ritmo y pulsar "pausa" en el momento exacto |
| El Grupo Familiar | 11 | Cadenas de mensajes, audios de 5 minutos, stickers y "buenos días" con flores | Silenciar el grupo con 3 interruptores |
| Dinosaurio de Chrome | 12 | Embestidas, rugido que lanza cactus, llama a los pterodáctilos | Reconectar el wifi activando 3 antenas; con internet desaparece |
| La Pestaña Fantasma | 13 | Se esconde entre 20 pestañas; solo se le oye | Seguir el sonido y cerrarla |
| Windows Update | 14 | "No apague su equipo", barra de progreso que retrocede, reinicios forzados | Usar Ctrl + Z y Noclip para llegar al 100% antes de que reinicie |

## Cosas curiosas que se pueden hacer

El escritorio está lleno de interacciones opcionales que hacen sentir que Pix vive dentro de una PC real.

### En el escritorio

- Arrastrar íconos con ayuda del Cursor para armar escaleras y puentes.
- Cambiar el fondo de pantalla: cada fondo cambia el clima del escritorio (playa, nieve, espacio sin gravedad).
- Abrir el menú Inicio y usarlo como ascensor.
- Entrar al reloj de la barra de tareas y adelantar la hora: si llega la medianoche, salen enemigos nocturnos.
- Subir y bajar el volumen: el ícono del parlante funciona como trampolín.

### En las aplicaciones

- **Spotify:** elegir la playlist del nivel; con reguetón las plataformas rebotan, con música clásica todo va lento. Saltarse una canción con anuncio te obliga a esperar 30 segundos.
- **WhatsApp:** mandar un sticker a un enemigo lo deja confundido; el "visto" en azul abre puertas.
- **Paint:** dibujar tus propias plataformas con el lápiz y borrar enemigos con el borrador.
- **Calculadora:** escribir 0.1134 y voltear la pantalla dice "hello" y abre un pasadizo.
- **Buscaminas:** minijuego opcional; cada mina que encuentras te da una bomba para el siguiente jefe.
- **Solitario:** al ganar, las cartas rebotan por todo el escritorio y destruyen enemigos.
- **Cámara web:** ves tu propio reflejo pixelado (una foto de Pix mirando al jugador).
- **Administrador de tareas:** "Finalizar tarea" sobre un enemigo lo elimina al instante, pero solo tienes 3 usos.
- **Configuración:** activar el modo oscuro apaga las luces del nivel y aparecen caminos ocultos.
- **Discord y TikTok:** salas de descanso donde otros personajes de juegos abandonados conversan y dan pistas.

## Easter eggs y secretos

- **Pantalla azul falsa:** en el nivel 9, una carpeta lleva a un pantallazo azul que en realidad es un nivel secreto con plataformas hechas de texto de error.
- **Konami Code:** ↑ ↑ ↓ ↓ ← → ← → B A en el menú principal desbloquea una skin de Pix en 8 bits.
- **Clippy olvidado:** en una carpeta de Documentos de 2003 vive Clippy; si hablas con él 10 veces, te revela la ubicación de todos los fragmentos de código.
- **Contraseña del Bloc de Notas:** escribir `pix.exe` abre un nivel oculto con la versión beta de *Crown Quest*.
- **Notas del Dev:** en la Papelera hay archivos de texto donde el desarrollador cuenta por qué cerró el estudio; juntas cuentan una historia triste.
- **Pausa larga:** si dejas el juego en pausa más de 5 minutos, Pix se sienta, saca un celular y se pone a jugar al dinosaurio de Chrome.
- **Consola secreta:** en System32 hay una consola donde funcionan comandos como `godmode`, `noclip` y `bighead`.
- **Minecraft escondido:** una carpeta .minecraft con un bloque de tierra que da una vida extra.
- **Error 404:** buscar cierta página en Chrome lleva a un nivel donde todo está "no encontrado" y Pix es invisible.
- **Créditos jugables:** los nombres de los créditos son plataformas y hay un último secreto al final de la lista.
- **Romper la cuarta pared:** al llegar al escritorio, el juego usa una captura del escritorio real del jugador como fondo, sacude la ventana del juego y saluda al jugador por el nombre de usuario de su PC.

## Finales

Tras vencer a Windows Update, Pix llega a la carpeta del código fuente original de *Crown Quest* y encuentra un comentario del desarrollador: `// algún día terminaré esto`. El jugador elige qué hacer.

1. **Final A: Terminar el juego.** Pix escribe el nivel final él mismo, vuelve a *Crown Quest* y por fin ve su pantalla de "FIN". El juego queda completo.
2. **Final B: Quedarse libre.** Pix decide no volver y se queda viviendo en el escritorio como mascota del sistema; en los créditos se le ve paseando entre los íconos.
3. **Final secreto: El Dev.** Si el jugador reunió todas las notas del desarrollador, aparece un mensaje nuevo en el Bloc de Notas escrito por el Dev, que vuelve a abrir el proyecto. Pix y el Dev terminan el juego juntos.

## Estilo visual, música y herramientas

**Estilo visual:** el Acto 1 es pixel art de 16 bits con colores vivos que se van apagando y rompiendo. Desde el Acto 2, Pix sigue siendo pixel art pero el escritorio y las apps se ven más limpias y modernas, para que se note el choque entre los dos mundos. Los glitches se muestran con colores separados (rojo, verde, azul), píxeles que se desplazan y pantallas que tiemblan.

**Música y sonido:** chiptune en el Acto 1 que se va distorsionando; en el escritorio, versiones en 8 bits de sonidos del sistema (inicio de Windows, error, notificación de WhatsApp). Cada glitch tiene un sonido de estática distinto.

### Herramientas

| Uso | Herramienta |
| --- | --- |
| Motor del juego | Pygame (`pygame-ce`) con Python |
| Mapas de niveles | Tiled + librería `pytmx` |
| Efectos glitch | `pygame.surfarray` + `numpy` |
| Captura del escritorio real | `PIL.ImageGrab` (Pillow) |
| Sprites y animaciones | Aseprite o Piskel (gratis, en navegador) |
| Música chiptune | BeepBox (gratis, en navegador) |
| Efectos de sonido | sfxr / jsfxr |

### Alcance para la entrega (demo)

1. Un nivel del Acto 1 con el glitch Clip funcionando.
2. La transición: Pix sale del mapa y cae al escritorio.
3. Uno o dos niveles de apps (por ejemplo, Bloc de Notas y el Dinosaurio de Chrome).

---

*Proyecto académico sin fines comerciales. Las marcas y personajes reales (Windows, Chrome, Spotify, WhatsApp, etc.) pertenecen a sus dueños y se usan solo como parodia.*
