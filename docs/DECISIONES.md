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
