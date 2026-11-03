# MECANICAS.md — Física, controles y glitches

Todos los valores están en píxeles de la resolución interna (480 × 270) y en segundos. Van en `settings.py` y se pueden ajustar al probar.

## Controles

| Acción | Teclado | Gamepad |
| --- | --- | --- |
| Moverse | ← → / A D | Stick izq. / D-pad |
| Mirar arriba / abajo | ↑ ↓ / W S | Stick izq. |
| Saltar | Espacio / Z | A |
| Atacar | X / J | X |
| Dash | Shift / K | B |
| Usar glitch equipado | C / L | Y |
| Cambiar glitch | Q / E | LB / RB |
| Interactuar / hablar | ↑ / W (cerca del objeto) | Stick arriba |
| Pausa | Esc / P | Start |

El input debe tener **buffer de salto** (0.10 s) y **coyote time** (0.08 s).

## Física de Pix

| Constante | Valor |
| --- | --- |
| `TILE_SIZE` | 16 |
| `PLAYER_HITBOX` | 10 × 14 |
| `RUN_SPEED` | 110 px/s |
| `ACCEL_GROUND` / `DECEL_GROUND` | 900 / 1100 px/s² |
| `ACCEL_AIR` | 600 px/s² |
| `GRAVITY` | 900 px/s² |
| `MAX_FALL_SPEED` | 300 px/s |
| `JUMP_VELOCITY` | -300 px/s (≈ 3 tiles de alto) |
| `JUMP_CUT_MULTIPLIER` | 0.45 (al soltar el botón en subida) |
| `COYOTE_TIME` | 0.08 s |
| `JUMP_BUFFER` | 0.10 s |
| `DASH_SPEED` / `DASH_TIME` / `DASH_COOLDOWN` | 260 px/s / 0.15 s / 0.6 s |
| Dash en el aire | 1 por salto (se recarga al tocar suelo) |

## Combate

| Constante | Valor |
| --- | --- |
| Vida máxima | 5 corazones |
| Daño de la espada | 1 |
| Hitbox de la espada | 14 × 10 delante de Pix, activa 0.12 s |
| Cooldown de ataque | 0.30 s |
| Combo | Hasta 3 golpes si se pulsa dentro de 0.25 s |
| Retroceso al recibir daño | 120 px/s horizontal, -150 px/s vertical |
| Invencibilidad tras daño | 1.0 s (sprite parpadea) |
| Caída al vacío | -1 corazón y reaparece en el último punto seguro |

Al morir: pantalla de "ERROR: player.exe dejó de funcionar" con opciones "Reintentar" (último checkpoint) y "Cerrar programa" (menú).

## Barra de estabilidad ("integridad del archivo")

| Constante | Valor |
| --- | --- |
| Máximo | 100 |
| Regeneración | 12 por segundo, empieza 1.0 s después de usar un glitch |
| Umbral de inestabilidad | Por debajo de 25 |

Efectos por debajo de 25: separación RGB leve en pantalla, y cada 2 s hay un 20 % de probabilidad de un "micro-error" de 0.5 s (controles izquierda/derecha invertidos o la pantalla salta 2 frames). Si llega a 0, Pix queda aturdido 1.5 s y pierde 1 corazón.

## Glitches

| Glitch | Coste | Duración | Cooldown | Efecto exacto |
| --- | --- | --- | --- | --- |
| Clip | 30 | 0.6 s | 1.0 s | Pix ignora colisión con tiles de la capa `glitch_walls`. Si termina dentro de un sólido, se le empuja al espacio libre más cercano. |
| Lag Clone | 25 | 4 s (vida del clon) | 1.5 s | Crea una copia estática en la posición actual; es una plataforma sólida de 10 × 14 y los enemigos la atacan. Máximo 1 clon. |
| Física rota | 35 | 3 s | 2.0 s | Invierte la gravedad de Pix (y de objetos marcados `affected_by_gravity_flip`). El sprite se voltea. |
| Copiar / Pegar | 20 + 20 | — | 1.0 s | Primer uso copia el objeto apuntado (caja, enemigo pequeño, plataforma marcada `copyable`); segundo uso lo pega donde está Pix. |
| Ctrl + Z | 40 | rebobina 3 s | 6 s | Guarda el estado de Pix cada frame (buffer de 180 frames: posición, velocidad, vida) y lo restaura hacia atrás con efecto visual de cinta. |
| Alt + Tab | 30 | instantáneo | 2.0 s | Teletransporta entre dos objetos `alt_tab_portal` enlazados en el mapa. |
| Noclip | 60 | 2 s | 10 s | Vuelo libre (8 direcciones, 140 px/s), sin colisiones ni daño. |

**Desbloqueo para la demo:** solo **Clip** (nivel 2). Lag Clone y Física rota quedan fuera de la demo.

## Coleccionables

- **Fragmentos de código `</>`:** 3 por nivel. Contador visible en pausa. Se guardan en `save.json`.
- **Corazón:** recupera 1 de vida.
- **Nota del Dev:** objeto que al tocarse abre un diálogo; se guarda como leída.

## Checkpoints

Objeto `checkpoint` en Tiled (aspecto: ícono de disquete). Al tocarlo guarda la posición y rellena la vida.
