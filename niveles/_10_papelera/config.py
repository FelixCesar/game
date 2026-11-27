"""AJUSTES DE PAPELERA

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
CORRUPTO_ARCHIVO_VIDA = 4

# Duración del aviso previo a un ataque, en segundos; mayor = más tiempo para reaccionar.
CORRUPTO_ARCHIVO_ADVERTENCIA = 0.85

# Descanso o vulnerabilidad tras un ataque, en segundos.
CORRUPTO_ARCHIVO_RECUPERACION = 3.4

# Velocidad de movimiento, en píxeles por segundo.
ARCHIVO_FRAGMENTO_VELOCIDAD = 80

# ==================== AJUSTES AVANZADOS ====================


# --- cinematicas/recycle_boss_intro_scene.py ---
# Duración total de la cinemática de entrada, en segundos.
PAPELERA_JEFE_INTRODUCCION_ESCENA_ENTRADA_DURACION = 11.0
# Instantes absolutos y sonidos de la entrada, en segundos.
PAPELERA_JEFE_INTRODUCCION_ESCENA_ENTRADA_SENALES = ((0.5, 'castle_signal.wav'), (2.6, 'land.wav'), (4.5, 'offline_charge.wav'), (6.2, 'guardian_swing.wav'), (8.1, 'checkpoint.wav'))

# --- cinematicas/recycle_ending_scene.py ---
# Duración de la cinemática de finalización o derrota, en segundos.
PAPELERA_CIERRE_ESCENA_GUARDADO_DURACION = 9.0
# Duración total de la cinemática de salida, en segundos.
PAPELERA_CIERRE_ESCENA_SALIDA_DURACION = 7.0
# Instantes absolutos y sonidos de la finalización, en segundos.
PAPELERA_CIERRE_ESCENA_GUARDADO_SENALES = ((0.3, 'ui_confirm.wav'), (1.6, 'intro_scrape.wav'), (3.0, 'checkpoint.wav'), (5.7, 'ui_move.wav'))
# Instantes absolutos y sonidos de la salida, en segundos.
PAPELERA_CIERRE_ESCENA_SALIDA_SENALES = ((0.3, 'castle_step.wav'), (1.7, 'intro_scrape.wav'), (3.8, 'land.wav'), (5.5, 'ui_confirm.wav'))

# --- cinematicas/recycle_entry_scene.py ---
# Duración total de la cinemática de entrada, en segundos.
PAPELERA_ENTRADA_ESCENA_ENTRADA_DURACION = 10.0
# Instantes absolutos y sonidos de la entrada, en segundos.
PAPELERA_ENTRADA_ESCENA_ENTRADA_SENALES = ((0.3, 'ui_confirm.wav'), (1.5, 'intro_scrape.wav'), (2.3, 'intro_pull.wav'), (4.7, 'land.wav'), (6.2, 'ui_move.wav'))

# --- escena.py ---
# Restore tiempo; valor en segundos.
PAPELERA_ESCENA_RESTAURAR_TIEMPO = 0.9
# Identificadores de los sonidos que utiliza el jefe de la Papelera.
PAPELERA_ESCENA_JEFE_SONIDOS = {'warn': 'castle_signal.wav', 'reload': 'castle_signal.wav', 'attack': 'offline_charge.wav'}
# Fragmentos de recuerdos que aparecen al recuperar archivos.
PAPELERA_ESCENA_RECUERDOS = ('Un borrador no es un fracaso.', 'Todavía queda el último fotograma.', 'No tuve tiempo de terminarlo.')

# --- jefes/corrupt_file.py ---
# Segundos antes de que desaparezca el proyectil.
ARCHIVO_FRAGMENTO_PERSISTENCIA = 3
# Nombre mostrado en la barra del jefe.
CORRUPTO_ARCHIVO_NOMBRE = 'El Archivo Corrupto'
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
CORRUPTO_ARCHIVO_TAMANO = (40, 44)
# True impide el daño directo normal; los jefes de puzzle usan su mecánica especial.
CORRUPTO_ARCHIVO_INVULNERABLE = True
# Pausa inicial o entre ataques, en segundos.
CORRUPTO_ARCHIVO_REPOSO = 1.2
# Duración de la fase de ataque, en segundos.
CORRUPTO_ARCHIVO_ATAQUE = 0.35
# Instante del impacto dentro del ataque, en segundos.
CORRUPTO_ARCHIVO_IMPACTO = 0.16

# --- Daño de enemigos, jefes y peligros ---
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
ARCHIVO_FRAGMENTO_DANO = s.DANO_ENEMIGOS
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
CORRUPTO_ARCHIVO_DANO = s.DANO_ENEMIGOS
# Daño de los peligros propios de este nivel, en corazones.
PAPELERA_ESCENA_PELIGRO_DANO = s.PELIGRO_DANO

# --- Pix en este nivel (se multiplican por los ajustes generales) ---
