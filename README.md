# NULL

Juego de plataformas 2D en Python + pygame-ce (proyecto académico). Pix, héroe de un juego retro
abandonado, usa glitches para escapar de su juego y caer al escritorio de Windows.

**Demo:** menú → Pradera Real (tutorial) → Castillo Sin Terminar (aprendes Clip y vences al
Guardián de Prueba) → el juego se rompe → escritorio → Bloc de Notas → Sin Conexión con el
Dinosaurio de Chrome → "Continuará…" y créditos.

## Cómo ejecutar

```bash
python -m venv .venv
.venv\Scripts\activate        # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Los sprites placeholder y los mapas ya están en `assets/`. Para regenerarlos:

```bash
python tools/gen_placeholders.py
python tools/build_maps.py
```

## Controles

| Acción | Teclado | Mando |
| --- | --- | --- |
| Moverse | ← → / A D | Stick izq. / cruceta |
| Saltar (mantén para saltar más alto) | Espacio / Z | A |
| Atacar (pulsa seguido: combo de 3) | X / J | X |
| Dash (uno en el aire por salto) | Shift / K | B |
| Usar el glitch equipado | C / L | Y |
| Cambiar de glitch | Q / E | LB / RB |
| Hablar, leer carteles, abrir íconos | ↑ / W | Stick arriba |
| Bajar de una plataforma de madera | ↓ + saltar | |
| Avanzar diálogos / aceptar | Enter / Espacio / Z | A |
| Elegir botón en ventanas | ← → | |
| Pausa | Esc / P | Start |

**Glitches:** Clip (se aprende en el nivel 2) atraviesa las paredes que parpadean. Cada uso gasta la
barra de estabilidad; si baja de 25 el juego empieza a fallar y si llega a 0 Pix queda aturdido y
pierde un corazón.

## Opciones

En el menú de Opciones (también desde la pausa):

- **Reducir efectos:** apaga la separación de colores, el ruido, las sacudidas y los saltos de imagen.
- **Cuarta pared:** el juego te saluda por tu nombre de usuario y sacude su ventana.
- **Captura del escritorio** (apagada por defecto): usa una captura de tu pantalla real como fondo
  del escritorio. Solo se usa en memoria; nunca se guarda.

La partida se guarda al tocar un disquete (checkpoint) en `%APPDATA%\NULL\save.json`.

## Desarrollo

- Documentación de diseño en `docs/` (empieza por `docs/GDD.md`); decisiones en `docs/DECISIONES.md`.
- Instrucciones para agentes de IA en `AGENTS.md`.
- Pruebas: `pytest` (incluye un recorrido automático de la demo completa).
- Con `DEBUG = True` en `settings.py`: **F1** hitboxes y FPS, **F2** siguiente nivel,
  **F3** vida infinita, **F5** recargar el nivel.
