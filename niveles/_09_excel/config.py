"""AJUSTES DE EXCEL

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
REFERENCIA_CELDA_VIDA = 4

# Duración del aviso previo a un ataque, en segundos; mayor = más tiempo para reaccionar.
REFERENCIA_CELDA_ADVERTENCIA = 1.0

# Tiempo disponible para responder al puzzle del jefe, en segundos.
REFERENCIA_CELDA_REVISION = 5.4

# Plataformas móviles: 1 normal, 0 quietas, 0.5 más lentas, 2 más rápidas.
MULTIPLICADOR_VELOCIDAD_PLATAFORMAS = 1.0

# ==================== AJUSTES AVANZADOS ====================


# --- cinematicas/excel_boss_intro_scene.py ---
# Duración total de la cinemática de entrada, en segundos.
EXCEL_JEFE_INTRODUCCION_ESCENA_ENTRADA_DURACION = 12.0
# Instantes absolutos y sonidos de la entrada, en segundos.
EXCEL_JEFE_INTRODUCCION_ESCENA_ENTRADA_SENALES = ((0.4, 'castle_signal.wav'), (1.8, 'guardian_stamp.wav'), (3.3, 'offline_charge.wav'), (3.8, 'shatter.wav'), (6.8, 'guardian_swing.wav'), (7.2, 'land.wav'), (8.8, 'ui_move.wav'), (10.8, 'castle_signal.wav'))

# --- cinematicas/excel_ending_scene.py ---
# Duración de la cinemática de finalización o derrota, en segundos.
EXCEL_CIERRE_ESCENA_GUARDADO_DURACION = 9.4
# Duración total de la cinemática de salida, en segundos.
EXCEL_CIERRE_ESCENA_SALIDA_DURACION = 7.4
# Instantes absolutos y sonidos de la finalización, en segundos.
EXCEL_CIERRE_ESCENA_GUARDADO_SENALES = ((0.3, 'ui_confirm.wav'), (1.4, 'offline_charge.wav'), (2.1, 'shatter.wav'), (4.8, 'checkpoint.wav'), (7.6, 'ui_move.wav'))
# Instantes absolutos y sonidos de la salida, en segundos.
EXCEL_CIERRE_ESCENA_SALIDA_SENALES = ((0.3, 'castle_step.wav'), (1.6, 'castle_signal.wav'), (2.6, 'intro_scrape.wav'), (4.7, 'land.wav'), (6.2, 'ui_confirm.wav'))

# --- cinematicas/excel_entry_scene.py ---
# Duración total de la cinemática de entrada, en segundos.
EXCEL_ENTRADA_ESCENA_ENTRADA_DURACION = 10.6
# Instantes absolutos y sonidos de la entrada, en segundos.
EXCEL_ENTRADA_ESCENA_ENTRADA_SENALES = ((0.3, 'ui_confirm.wav'), (1.1, 'error.wav'), (2.3, 'castle_step.wav'), (3.2, 'intro_scrape.wav'), (4.8, 'ui_move.wav'), (5.8, 'checkpoint.wav'), (8.5, 'land.wav'), (9.8, 'ui_move.wav'))

# --- escena.py ---
# Identificador de la pista musical; debe existir en el catálogo de recursos.
EXCEL_ESCENA_JEFE_MUSICA = 'excel_boss.wav'
# Espera antes de volver a utilizar la acción, en segundos.
EXCEL_ESCENA_ELECCION_RECARGA = 0.35

# --- jefes/ref_cell.py ---
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
REFERENCIA_CELDA_TAMANO = (48, 48)
# True impide el daño directo normal; los jefes de puzzle usan su mecánica especial.
REFERENCIA_CELDA_INVULNERABLE = True
# Pausa inicial o entre ataques, en segundos.
REFERENCIA_CELDA_REPOSO = 1.2
# Duración de lanzamiento del ataque, en segundos.
REFERENCIA_CELDA_LANZAMIENTO = 0.4
# Duración del aturdimiento, en segundos.
REFERENCIA_CELDA_TAMBALEO = 1.0
# Nombre mostrado en la barra del jefe.
REFERENCIA_CELDA_NOMBRE = 'La Celda #¡REF!'
# Valores de A1, B1 y C1 en cada ronda del jefe de Excel.
REFERENCIA_CELDA_VALORES = ((2, 8, 3), (4, 7, 5), (6, 2, 9), (7, 3, 8))
# Resultado correcto de cada ronda; conservar su correspondencia con VALUES y OPTIONS.
REFERENCIA_CELDA_TOTALES = (5, 11, 11, 10)

# --- Daño de enemigos, jefes y peligros ---
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
REFERENCIA_CELDA_DANO = s.DANO_ENEMIGOS

# --- Pix en este nivel (se multiplican por los ajustes generales) ---
