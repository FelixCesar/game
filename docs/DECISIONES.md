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
