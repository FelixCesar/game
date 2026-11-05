# DECISIONES.md — Registro de decisiones

Cuando la documentación sea ambigua o haya que elegir entre opciones, anota aquí la decisión para que todo el equipo (y los agentes) la sigan.

| Fecha | Decisión | Motivo | Archivos afectados |
| --- | --- | --- | --- |
| 2026-11-02 | La demo solo incluye el glitch Clip | Reducir alcance para la entrega académica | MECANICAS.md, TAREAS.md |
| 2026-11-02 | Resolución interna 480 × 270 con escalado entero | Pixel art nítido y compatible con 16:9 | ARQUITECTURA.md |
| 2026-11-02 | La raíz del proyecto es la carpeta actual (`null_docs/`), que ya tiene `AGENTS.md` y `docs/` | Evitar mover archivos; equivale a `null/` en ARQUITECTURA.md | ARQUITECTURA.md |
| 2026-11-02 | Guardián, fase 2: levanta un escudo que se comporta como `glitch_walls` (sólido salvo con Clip activo). Pix lo atraviesa con Clip y le pega desde dentro | Clip solo afecta a lo que es "colisión rota"; así no hace falta una regla nueva | PERSONAJES.md |
| 2026-11-02 | El muro de cactus de Sin Conexión se pinta en la capa `glitch_walls` con tiles de cactus | Clip solo atraviesa tiles de esa capa | NIVELES.md |
| 2026-11-02 | En el auto-scroll Pix puede saltar y hacer dash | El dash ya existe; prohibirlo sería código extra | PERSONAJES.md |
| 2026-11-02 | Reto "GUARDAR": objetos `letter_key` que se golpean en orden; un error reinicia la palabra. Son distintos del enemigo "Letra suelta" | El GDD decía "escribir" y NIVELES "golpear"; golpear reutiliza el ataque | NIVELES.md |
| 2026-11-02 | Nuevos tipos de objeto en Tiled: `letter_key`, `chaser`, `antenna` | Faltaban para los niveles de la demo | NIVELES.md |
| 2026-11-02 | La captura del escritorio real viene **desactivada** por defecto (`FOURTH_WALL_CAPTURE = False`); nombre de usuario y sacudida sí activados | Privacidad: la captura muestra la pantalla real de quien juega | settings.py |
| 2026-11-02 | La propiedad de los pickups se llama `pickup_id` en vez de `id` | `id` está reservado en Tiled/pytmx y rompe la carga del mapa | NIVELES.md |
| 2026-11-02 | Caer al vacío quita 1 corazón y reaparece en el último checkpoint (o el inicio), no en el "último punto seguro" | Más simple y evita reaparecer al borde del mismo hueco | MECANICAS.md |
| 2026-11-02 | Combo: el siguiente tajo encadena si se pulsa dentro de 0,25 s tras terminar el anterior; el cooldown de 0,30 s solo se aplica tras el 3.er golpe | Con cooldown entre cada golpe el combo era imposible (0,30 > 0,25) | MECANICAS.md |
| 2026-11-02 | Los fragmentos recogidos cuentan al momento, pero se escriben a disco al tocar un checkpoint | Un solo punto de guardado, igual que la posición | save.py |
| 2026-11-02 | Velocidades de enemigos (no definidas en los docs) en `settings.py`: slime 30, guardia 35 / embestida 140, murciélago 70 px/s | Valores de partida para ajustar al probar | settings.py |
| 2026-11-02 | Un glitch se puede usar aunque la barra no alcance para el coste: la barra baja a 0 y Pix queda aturdido 1,5 s y pierde 1 corazón | Es el castigo que describe el GDD por abusar de los glitches | MECANICAS.md |
| 2026-11-02 | "Reducir efectos" apaga la separación RGB, el ruido, el desplazamiento de líneas, la sacudida y el salto de frames; el parpadeo de `glitch_walls` se mantiene | El parpadeo es información de juego (qué paredes se atraviesan) | ARTE_Y_AUDIO.md |
| 2026-11-02 | Los `trigger` del mapa se implementan en la fase 4 (no en la 5) y el aviso de desbloqueo es un cartel temporal hasta tener DialogScene | Hacía falta para desbloquear Clip en el mapa de pruebas | TAREAS.md |
| 2026-11-04 | Los mapas se generan con `tools/build_maps.py` (tramos en código) en vez de dibujarse en Tiled | Diseño reproducible y verificable con pruebas; un mapa editado a mano en Tiled se quita de `MAPS` para no sobrescribirlo | NIVELES.md |
| 2026-11-04 | El tileset placeholder gana un 6.º tile (tabla de madera) para las plataformas de un sentido | Antes eran iguales que la piedra y no se distinguían | ARTE_Y_AUDIO.md |
| 2026-11-04 | Las salidas (`exit`) no funcionan mientras quede un jefe vivo en el nivel | Así "el borde sin pared" del nivel 2 solo se abre al vencer al Guardián | NIVELES.md |
| 2026-11-04 | Guardián, fase 2: "salta al centro" = salta a su posición inicial, que en el mapa es el centro de la arena | Evita una propiedad extra en Tiled | PERSONAJES.md |
| 2026-11-04 | "Jugar" continúa en el nivel guardado (`save.json`), o en `level1` si no hay | El guardado ya registra el nivel; no hace falta un menú de partidas | title_scene.py |
| 2026-11-04 | Nivel 2: suelo en la fila 12 (no 14) para que quepa la sala secreta bajo el suelo glitch | Con el suelo en la fila 14 no había altura para la sala | NIVELES.md |
| 2026-11-04 | Opciones de cuarta pared separadas: "Cuarta pared" (saludo con el nombre y sacudir la ventana, activada) y "Captura del escritorio" (desactivada). La captura solo vive en memoria | La captura muestra la pantalla real; el resto es inofensivo | ARQUITECTURA.md, settings.py |
| 2026-11-04 | La captura incluye la propia ventana del juego congelada (no se minimiza antes de capturar) | Minimizar y restaurar la ventana es frágil entre sistemas; el efecto sigue funcionando | fourth_wall.py |
| 2026-11-04 | La ventana se sacude con `pygame.display.set_window_position`; en pantalla completa o sin soporte se sacude la cámara | `Window.from_display_module()` está obsoleto en pygame-ce | fourth_wall.py |
| 2026-11-04 | El escritorio reutiliza `Player` y `Tilemap`: la barra de tareas es la fila 16 sólida y los íconos son plataformas de un sentido en escalera (subidas de 2 tiles) | Misma física que en los niveles, sin código nuevo de colisiones | desktop_scene.py |
| 2026-11-04 | Hitos de historia en `save.json` → `flags` (`desktop_intro`, `notepad_done`). Tras el crash, "Jugar" continúa en el escritorio | El diálogo de bienvenida y el barrido de Defender salen solo la primera vez | save.py |
| 2026-11-04 | El Bloc de Notas mide 80 filas (no ~140): tres tramos verticales y la sala final | Mantiene el ritmo de la persecución (~15 s) sin tramos de relleno | NIVELES.md |
| 2026-11-04 | El Cursor de texto es una línea horizontal que sube y borra las plataformas que deja atrás; tocarla quita 2 corazones y lanza a Pix hacia arriba | En un nivel vertical "avanzar desde abajo" es subir | PERSONAJES.md |
| 2026-11-04 | El muro de palabras tachadas es vertical (se cruza corriendo con Clip), no un techo | Atravesar un techo con Clip depende del momento exacto del salto y era injusto | NIVELES.md |
| 2026-11-04 | En Sin Conexión Pix corre solo a la velocidad del auto-scroll; el aviso "Usa tu glitch" sale al llegar cerca del muro (≈60 s), no por reloj | Mismo resultado y no depende de cuánto retrasen los golpes | NIVELES.md |
| 2026-11-04 | Al abrir un ícono del escritorio y al salir de un nivel se reemplaza la escena (la pila es siempre [menú, escena]) | "Salir al menú" y "Cerrar programa" siguen funcionando igual en todas partes | desktop_scene.py, level_scene.py |
| 2026-11-04 | La revisión final de la demo es un recorrido automático (`test_full_demo_path_twice`) que la completa dos veces; falta una partida humana completa | No se puede jugar con teclado desde el agente | TAREAS.md |
