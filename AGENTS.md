# AGENTS.md — Instrucciones para el agente de IA

Este repositorio contiene **NULL**, un juego de plataformas 2D en Python + Pygame (pygame-ce). Es un proyecto académico sin fines comerciales.

## Qué es el juego (en una frase)

Pix, el héroe de un juego retro abandonado (*Crown Quest*), usa glitches (errores de código) para escapar de su juego, caer al escritorio de Windows y enfrentarse a las aplicaciones de la PC.

## Orden de lectura de la documentación

Lee estos archivos antes de escribir código, en este orden:

1. `docs/GDD.md` — visión completa del juego (historia, actos, jefes, easter eggs).
2. `docs/ARQUITECTURA.md` — estructura de carpetas, clases y flujo del código.
3. `docs/MECANICAS.md` — física del jugador, glitches y valores numéricos exactos.
4. `docs/PERSONAJES.md` — protagonista, NPCs, enemigos y jefes con sus estados y ataques.
5. `docs/NIVELES.md` — diseño de cada nivel y convenciones de los mapas de Tiled.
6. `docs/ARTE_Y_AUDIO.md` — resolución, paleta, sprites, placeholders y sonidos.
7. `docs/TAREAS.md` — backlog por fases. **Es tu lista de trabajo.**

## Reglas de trabajo

1. **Trabaja por fases**, en el orden de `docs/TAREAS.md`. No empieces una fase sin terminar la anterior.
2. Al terminar una tarea, márcala `[x]` en `TAREAS.md` y verifica sus criterios de aceptación.
3. **Alcance:** la meta es la **DEMO** (fases 0 a 7). No implementes niveles fuera de la demo hasta que la demo esté completa y jugable de principio a fin.
4. **El juego siempre debe arrancar.** Después de cada tarea, `python main.py` debe abrir y funcionar sin errores.
5. **Placeholders primero:** si no existe un sprite o sonido, usa rectángulos de color o genera sprites simples por código (`tools/gen_placeholders.py`). Nunca bloquees el avance por falta de arte.
6. Los valores numéricos (velocidad, gravedad, daño, cooldowns) van en `settings.py` o en constantes de clase, nunca "mágicos" en medio del código.
7. No agregues dependencias fuera de las listadas en `ARQUITECTURA.md` sin justificarlo.
8. Si algo de la documentación es ambiguo, elige la opción más simple, déjala anotada en `docs/DECISIONES.md` y sigue.

## Estilo de código

- Python 3.11 o superior.
- Identificadores (variables, clases, funciones) en **inglés**; comentarios y docstrings en **español**.
- Clases en `PascalCase`, funciones y variables en `snake_case`, constantes en `MAYUSCULAS`.
- Type hints en funciones públicas.
- Un archivo por clase importante (jugador, cada jefe, cada glitch, cada escena).
- Formatear con `black` (línea de 100 caracteres).

## Cómo ejecutar

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Atajos de desarrollo (solo con `DEBUG = True` en `settings.py`):

- `F1`: mostrar hitboxes y FPS.
- `F2`: saltar al siguiente nivel.
- `F3`: vida infinita.
- `F5`: recargar el nivel actual.

## Pruebas

- La lógica pura (física, cooldowns, barra de estabilidad, rebobinado, carga de niveles) se prueba con `pytest` en `tests/`.
- Ejecuta `pytest` antes de dar una fase por terminada.

## Definición de "terminado" para la demo

Un jugador puede: abrir el juego → menú principal → nivel 1 (tutorial) → nivel 2 (aprende Clip) → secuencia de "crash" → escritorio → nivel Bloc de Notas → nivel Sin Conexión con el jefe Dinosaurio → pantalla de "Continuará" con créditos. Sin errores ni cierres inesperados.
