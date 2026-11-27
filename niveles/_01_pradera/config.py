"""AJUSTES DE PRADERA

1. Cambia un número en AJUSTES RÁPIDOS.
2. Guarda el archivo y vuelve a abrir JUGAR.bat.
3. Los demás controles están abajo, en AJUSTES AVANZADOS.
"""
import settings as s

# s.ALGO significa «usar el valor general de settings.py». Para cambiar solo este nivel,
# sustituye s.ALGO por el valor que indica el comentario.

# ==================== AJUSTES RÁPIDOS ====================

# Velocidad de Pix solo en este nivel: 1 normal, 0.5 mitad, 2 doble. El dash se ajusta aparte.
MULTIPLICADOR_VELOCIDAD_JUGADOR = 1.0

# Fuerza del salto: 1 normal, 0.5 menos impulso, 2 más impulso.
MULTIPLICADOR_SALTO_JUGADOR = 1.0

# Caída de Pix: 1 normal, 0.5 más suave, 2 más rápida.
MULTIPLICADOR_GRAVEDAD_JUGADOR = 1.0

# Velocidad del dash: 1 normal, 0.5 mitad, 2 doble. No cambia cuánto dura.
MULTIPLICADOR_IMPULSO_JUGADOR = 1.0

# Velocidad de movimiento, en píxeles por segundo. Valor de referencia: 30.
BABA_VELOCIDAD = s.BABA_VELOCIDAD

# Vida inicial; cantidad de daño necesario para derrotar al enemigo o jefe. Valor de
# referencia: 1.
BABA_VIDA = s.BABA_VIDA

# Vida inicial; cantidad de daño necesario para derrotar al enemigo o jefe. Valor de
# referencia: 1.
MURCIELAGO_VIDA = s.MURCIELAGO_VIDA

# Velocidad de picado del murciélago hacia Pix, en píxeles por segundo. Valor de referencia: 70.
MURCIELAGO_PICADO_VELOCIDAD = s.MURCIELAGO_PICADO_VELOCIDAD

# ==================== AJUSTES AVANZADOS ====================


# --- Predeterminados heredados de settings.py ---
# Altura de la oscilación del murciélago, en píxeles.
MURCIELAGO_AMPLITUD = s.MURCIELAGO_AMPLITUD
# Fotogramas por segundo de esta animación; no cambia la velocidad física.
MURCIELAGO_ANIMACION_FOTOGRAMAS_SEGUNDO = s.MURCIELAGO_ANIMACION_FOTOGRAMAS_SEGUNDO
# Frecuencia de la oscilación del murciélago, en ciclos por segundo.
MURCIELAGO_FRECUENCIA = s.MURCIELAGO_FRECUENCIA
# Distancia a la que el murciélago detecta a Pix, en píxeles.
MURCIELAGO_VISION = s.MURCIELAGO_VISION
# Fotogramas por segundo de esta animación; no cambia la velocidad física.
BABA_ANIMACION_FOTOGRAMAS_SEGUNDO = s.BABA_ANIMACION_FOTOGRAMAS_SEGUNDO
# Segundos de la animación de derrota del slime.
BABA_DERROTA_TIEMPO = s.BABA_DERROTA_TIEMPO

# --- arte/pradera_art.py ---
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
PRADERA_ARTE_VISTA_TAMANO = (240, 135)
# Pix altura; medidas en píxeles del juego.
PRADERA_ARTE_JUGADOR_ALTO = 18
# Protección opacidad; opacidad entre 0 (invisible) y 255 (opaco).
PRADERA_ARTE_PROTECCION_OPACIDAD = 160
# Ampliación del fondo de Pradera para cubrir los bordes de la cámara; 1.0 es escala normal.
PRADERA_ARTE_FONDO_SOBRANTE = 1.12

# --- cinematicas/villager_scene.py ---
# Intro tiempo; valor en segundos.
ALDEANO_ESCENA_INTRODUCCION_TIEMPO = 0.8
# Outro tiempo; valor en segundos.
ALDEANO_ESCENA_DESPEDIDA_TIEMPO = 0.7
# Fracción de la altura ocupada por cada banda de cine; valor entre 0 y 1.
ALDEANO_ESCENA_BARRA_FRACCION = 0.055
# Posición vertical del panel de diálogo como fracción de la altura; entre 0 y 1.
ALDEANO_ESCENA_PANEL_SUPERIOR = 0.73
# Tamaño del texto como fracción de la altura de la ventana; no son píxeles.
ALDEANO_ESCENA_FUENTE_FRACCION = 0.022
# Tiempo de respuesta de los gestos durante el diálogo, en segundos.
ALDEANO_ESCENA_GESTO_RESPUESTA = 0.18

# --- enemigos/bat.py ---
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
MURCIELAGO_TAMANO = (12, 8)

# --- enemigos/slime.py ---
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
BABA_TAMANO = (14, 10)

# --- Daño de enemigos, jefes y peligros ---
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
MURCIELAGO_DANO = s.DANO_ENEMIGOS
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
BABA_DANO = s.DANO_ENEMIGOS

# --- Pix en este nivel (se multiplican por los ajustes generales) ---
