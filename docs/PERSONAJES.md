# PERSONAJES.md — Protagonista, NPCs, enemigos y jefes

Los tamaños son del sprite / hitbox en píxeles. Los marcados **[DEMO]** son obligatorios para la demo.

## Protagonista

### Pix [DEMO]

- **Quién es:** caballerito de 16 bits, héroe de *Crown Quest* (2009). Valiente, algo ingenuo, habla con frases de videojuego antiguo ("¡Ha llegado el héroe!").
- **Aspecto:** armadura azul, capa roja, casco con pluma amarilla, espada corta. Sprite 16 × 16, hitbox 10 × 14.
- **Animaciones:** `idle` (4 frames), `run` (6), `jump` (2), `fall` (2), `dash` (3), `attack` (4 × 3 variantes de combo), `hurt` (2), `death` (6, se pixela y desaparece), `glitch` (3, con colores separados).
- **Evolución visual:** desde el Acto 2 tiene píxeles "sueltos" que parpadean alrededor, indicando que ya no pertenece a su juego.

## NPCs y aliados

| Personaje | Rol | Aparece en | Notas |
| --- | --- | --- | --- |
| Aldeano Lorem [DEMO] | Tutorial; solo habla "lorem ipsum" hasta que el texto se "arregla" y explica los controles | Nivel 1 | Sprite 16 × 16 |
| Cartel TODO [DEMO] | Señales con texto de desarrollador: "TODO: poner enemigo aquí" | Niveles 1-2 | Interactuable |
| Cursor [DEMO] | Puntero del mouse; en el escritorio guía a Pix y lo lleva a los íconos | Escritorio | 12 × 19, flota |
| Clippy | Asistente olvidado; da pistas y consejos inútiles | Carpeta Documentos | Fuera de la demo |
| El Dev | Autor de *Crown Quest*; solo en notas y en el final | Notas, final | Nunca se le ve la cara |

## Enemigos comunes

| Enemigo | Dónde | Vida | Comportamiento | Daño |
| --- | --- | --- | --- | --- |
| Slime de 16 bits [DEMO] | Nivel 1 | 1 | Patrulla entre dos puntos, se da la vuelta en bordes | 1 |
| Murciélago | Nivel 1-3 | 1 | Vuela en onda seno, baja hacia Pix al verlo | 1 |
| Guardia Missing [DEMO] | Nivel 2 | 2 | Cubo rosa con texto MISSING; patrulla y embiste cuando Pix está a 5 tiles | 1 |
| Antorcha flotante [DEMO] | Nivel 2 | — | Obstáculo: sube y baja, quema al contacto | 1 |
| Letra suelta [DEMO] | Bloc de Notas | 1 | Letras mayúsculas que saltan como ranas | 1 |
| Cursor de texto [DEMO] | Bloc de Notas | — | Barra vertical parpadeante que avanza borrando plataformas; invencible, hay que escapar | 2 |
| Cactus [DEMO] | Sin Conexión | — | Obstáculo estático en el auto-scroll | 1 |
| Pterodáctilo pixelado [DEMO] | Sin Conexión | 1 | Vuela recto a altura alta o baja | 1 |
| Pop-up de error | Escritorio | 2 | Ventana que aparece y dispara botones "Aceptar" | 1 |
| Windows Defender | Acto 2 (recurrente) | — | Rayo de escaneo verde que barre la pantalla; si toca a Pix lo manda a "cuarentena" (minireto) | — |

## Jefes

Todos heredan de `BossBase`: vida, fases, barra de vida arriba de la pantalla con nombre, patrón de ataques en máquina de estados, pantalla de "jefe derrotado" que da el premio.

### Guardián de Prueba (mini-jefe del nivel 2) [DEMO]

- **Qué es:** un caballero sin terminar, mitad sprite y mitad wireframe.
- **Vida:** 8.
- **Fase 1:** camina y lanza un tajo cada 2 s; protegido por una pared `glitch_walls` detrás de la cual se esconde.
- **Fase 2 (≤ 4 de vida):** salta al centro y levanta un escudo 2 s que funciona como `glitch_walls` (sólido salvo con Clip); Pix lo atraviesa con Clip y le pega desde dentro.
- **Premio:** salida del nivel → secuencia de crash.

### Rey Placeholder (nivel 4)

- **Vida:** 16. Cambia de forma cada 10 s entre caballero, dragón y cubo gris.
- Solo recibe daño cuando está en forma de cubo (4 s de ventana).
- Ataques: espada (caballero), bola de fuego (dragón), rebote por la sala (cubo).

### Dinosaurio de Chrome (nivel Sin Conexión) [DEMO]

- **Qué es:** el dinosaurio gris de la página "No hay conexión a internet", en tamaño grande (48 × 52).
- **Vida:** 3 "antenas" que reconectan el wifi (no se le pega directamente).
- **Fase 0 (intro):** auto-scroll; Pix corre automáticamente; el jugador salta y hace dash. El dinosaurio corre detrás en el fondo.
- **Fase 1:** al usar un glitch, el dino rompe la cuarta pared ("¿QUIÉN ESTÁ EN MI JUEGO?") y entra a la arena. Ataques: embestida horizontal (avisa con 0.8 s de parpadeo), salto que deja caer cactus, rugido que llama 2 pterodáctilos.
- **Mecánica de victoria:** en la arena aparecen 3 antenas de wifi (una por vez). Pix debe atacar la antena 3 veces mientras esquiva. Cada antena activada suma una barra de señal arriba.
- **Fase 2 (tras 2 antenas):** más rápido, alterna embestidas dobles.
- **Derrota:** con 3 barras de señal, la página carga, el dinosaurio se desintegra en píxeles y aparece el texto "Conexión restablecida".

### Otros jefes (fuera de la demo)

| Jefe | Nivel | Resumen |
| --- | --- | --- |
| El Autocorrector | Word | Cambia plataformas por palabras; se vence escribiendo mal |
| La Celda #¡REF! | Excel | Lanza fórmulas; se vence forzando #¡DIV/0! |
| El Archivo Corrupto | Papelera | Lanza fragmentos de archivos; Clip a su núcleo |
| DJ Shuffle | Spotify | Ataques al ritmo; pausar en el momento exacto |
| El Grupo Familiar | WhatsApp | Spam de mensajes; silenciar con 3 interruptores |
| La Pestaña Fantasma | YouTube | Se esconde entre pestañas; seguir el sonido |
| Windows Update | Carpeta raíz | Barra de progreso que retrocede; Ctrl + Z + Noclip |

## Diálogos de ejemplo

- Aldeano Lorem: "Lorem ipsum dolor sit amet… ¡Oh! Perdón, alguien olvidó escribir mi texto. Usa ESPACIO para saltar."
- Cartel: "TODO: terminar este puente antes del lanzamiento."
- Pix al ver el escritorio: "¿Qué reino es este? Los castillos son… ¿íconos?"
- Cursor: "Click. Click. Sígueme, cosa pequeña."
- Dinosaurio: "LLEVO AÑOS CORRIENDO SOLO. NADIE ENTRA A MI JUEGO."
- Pantalla de victoria: "Conexión restablecida. Continuará…"
