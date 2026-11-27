"""AJUSTES DE SPOTIFY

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

# Vida inicial; cantidad de daño necesario para derrotar al enemigo o jefe.
DJ_ALEATORIO_VIDA = 4

# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva. Valor de
# referencia: 1.
DJ_ALEATORIO_DANO = s.DANO_ENEMIGOS

# Segundos entre pulsos musicales; 60/BPM.
SPOTIFY_ESCENA_PULSO = 60 / 96

# Tolerancia alrededor del pulso para aceptar una pulsación, en segundos.
SPOTIFY_ESCENA_VENTANA = 0.16

# Plataformas móviles: 1 normal, 0 quietas, 0.5 más lentas, 2 más rápidas.
MULTIPLICADOR_VELOCIDAD_PLATAFORMAS = 1.0

# ==================== AJUSTES AVANZADOS ====================


# --- cinematicas/spotify_boss_intro_scene.py ---
# Duración total de la cinemática de entrada, en segundos.
SPOTIFY_JEFE_INTRODUCCION_ESCENA_ENTRADA_DURACION = 12.5
# Instantes absolutos y sonidos de la entrada, en segundos.
SPOTIFY_JEFE_INTRODUCCION_ESCENA_ENTRADA_SENALES = ((0.3, 'spotify_downbeat.wav'), (2.2, 'ui_move.wav'), (3.1, 'ui_move.wav'), (4.0, 'spotify_downbeat.wav'), (4.625, 'spotify_tick.wav'), (5.25, 'offline_charge.wav'), (5.875, 'spotify_tick.wav'), (6.5, 'ui_move.wav'), (8.375, 'ui_confirm.wav'), (10.0, 'spotify_downbeat.wav'))

# --- cinematicas/spotify_ending_scene.py ---
# Duración de la cinemática de finalización o derrota, en segundos.
SPOTIFY_CIERRE_ESCENA_GUARDADO_DURACION = 9.0
# Duración total de la cinemática de salida, en segundos.
SPOTIFY_CIERRE_ESCENA_SALIDA_DURACION = 7.0
# Instantes absolutos y sonidos de la finalización, en segundos.
SPOTIFY_CIERRE_ESCENA_GUARDADO_SENALES = ((0.2, 'ui_confirm.wav'), (1.4, 'ui_back.wav'), (4.2, 'checkpoint.wav'), (7.0, 'ui_move.wav'))
# Instantes absolutos y sonidos de la salida, en segundos.
SPOTIFY_CIERRE_ESCENA_SALIDA_SENALES = ((0.3, 'castle_step.wav'), (1.7, 'intro_scrape.wav'), (4.2, 'land.wav'), (5.5, 'ui_confirm.wav'))

# --- cinematicas/spotify_entry_scene.py ---
# Duración total de la cinemática de entrada, en segundos.
SPOTIFY_ENTRADA_ESCENA_ENTRADA_DURACION = 10.0
# Instantes absolutos y sonidos de la entrada, en segundos.
SPOTIFY_ENTRADA_ESCENA_ENTRADA_SENALES = ((0.3, 'ui_confirm.wav'), (1.5, 'intro_scrape.wav'), (2.2, 'spotify_downbeat.wav'), (2.825, 'spotify_tick.wav'), (3.45, 'spotify_tick.wav'), (4.075, 'spotify_tick.wav'), (4.7, 'land.wav'), (4.7, 'spotify_downbeat.wav'), (5.325, 'spotify_tick.wav'), (5.95, 'spotify_tick.wav'), (6.2, 'ui_move.wav'), (6.575, 'spotify_tick.wav'), (7.2, 'spotify_downbeat.wav'))

# --- escena.py ---

# --- jefes/dj_shuffle.py ---
# Nombre mostrado en la barra del jefe.
DJ_ALEATORIO_NOMBRE = 'DJ Shuffle'
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
DJ_ALEATORIO_TAMANO = (44, 52)
# True impide el daño directo normal; los jefes de puzzle usan su mecánica especial.
DJ_ALEATORIO_INVULNERABLE = True
# Segundos entre pulsos musicales; 60/BPM.
DJ_ALEATORIO_PULSO = 60 / 96
# Tiempo disponible para acertar la pausa de la mesa del DJ, en segundos.
DJ_ALEATORIO_PAUSA_VENTANA = 0.22

# --- Daño de enemigos, jefes y peligros ---
# Daño de los peligros propios de este nivel, en corazones.
SPOTIFY_ESCENA_PELIGRO_DANO = s.PELIGRO_DANO

# --- Pix en este nivel (se multiplican por los ajustes generales) ---
