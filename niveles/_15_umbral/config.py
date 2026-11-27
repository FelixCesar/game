"""AJUSTES DE UMBRAL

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
UMBRAL_CURSOR_VIDA = 9

# Duración del aviso previo al ataque, en segundos.
UMBRAL_CURSOR_AVISO_TIEMPO = 1.15

# Duración de la fase de ataque, en segundos.
UMBRAL_CURSOR_ATAQUE_TIEMPO = 0.6

# Descanso o vulnerabilidad tras un ataque, en segundos.
UMBRAL_CURSOR_RECUPERACION_TIEMPO = 1.65

# Velocidad del arrastre de selección del jefe final, en píxeles del juego por segundo.
UMBRAL_CURSOR_ARRASTRE_VELOCIDAD = 110

# ==================== AJUSTES AVANZADOS ====================



# --- cinematicas/threshold_betrayal_scene.py ---
# Duración total de la cinemática de entrada, en segundos.
UMBRAL_TRAICION_ESCENA_ENTRADA_DURACION = 18.0
# Instantes absolutos y sonidos de la entrada, en segundos.
UMBRAL_TRAICION_ESCENA_ENTRADA_SENALES = ((0.3, 'intro_click.wav'), (3.0, 'intro_scrape.wav'), (5.6, 'castle_signal.wav'), (6.0, 'guardian_swing.wav'), (8.2, 'offline_charge.wav'), (9.0, 'shatter.wav'), (10.4, 'intro_scrape.wav'), (12.6, 'castle_signal.wav'), (16.2, 'land.wav'))

# --- jefes/cursor_boss.py ---
# Nombre mostrado en la barra del jefe.
CURSOR_JEFE_NOMBRE = 'Cursor / acceso denegado'
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
CURSOR_JEFE_TAMANO = (30, 32)
# Vida inicial; cantidad de daño necesario para derrotar al enemigo o jefe.
CURSOR_JEFE_VIDA = 12
# Duración del aviso previo al ataque, en segundos.
CURSOR_JEFE_AVISO_TIEMPO = 1.0
# Duración de la fase de ataque, en segundos.
CURSOR_JEFE_ATAQUE_TIEMPO = 0.35
# Descanso o vulnerabilidad tras un ataque, en segundos.
CURSOR_JEFE_RECUPERACION_TIEMPO = 1.35
# Velocidad de movimiento, en píxeles por segundo.
CURSOR_JEFE_ARRASTRE_VELOCIDAD = 180

# --- jefes/threshold_cursor.py ---

# --- Daño de enemigos, jefes y peligros ---
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
CURSOR_JEFE_DANO = s.DANO_ENEMIGOS
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
UMBRAL_CURSOR_DANO = s.DANO_ENEMIGOS

# --- Pix en este nivel (se multiplican por los ajustes generales) ---
