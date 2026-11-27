"""AJUSTES DE WORD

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
AUTOCORRECTOR_VIDA = 5

# Duración del aviso previo a un ataque, en segundos; mayor = más tiempo para reaccionar.
AUTOCORRECTOR_ADVERTENCIA = 0.8

# Tiempo disponible para responder al puzzle del jefe, en segundos.
AUTOCORRECTOR_REVISION = 3.2

# Velocidad de movimiento, en píxeles por segundo.
CORRECCION_MARCA_VELOCIDAD = 100

# Plataformas móviles: 1 normal, 0 quietas, 0.5 más lentas, 2 más rápidas.
MULTIPLICADOR_VELOCIDAD_PLATAFORMAS = 1.0

# ==================== AJUSTES AVANZADOS ====================


# --- cinematicas/word_ending_scene.py ---
# Duración de la cinemática de finalización o derrota, en segundos.
WORD_CIERRE_ESCENA_GUARDADO_DURACION = 11.6
# Duración total de la cinemática de salida, en segundos.
WORD_CIERRE_ESCENA_SALIDA_DURACION = 8.0
# Instantes absolutos y sonidos de la finalización, en segundos.
WORD_CIERRE_ESCENA_GUARDADO_SENALES = ((0.2, 'offline_charge.wav'), (1.5, 'ui_back.wav'), (2.5, 'error.wav'), (4.3, 'intro_scrape.wav'), (5.7, 'shatter.wav'), (7.5, 'checkpoint.wav'), (10, 'ui_move.wav'))
# Instantes absolutos y sonidos de la salida, en segundos.
WORD_CIERRE_ESCENA_SALIDA_SENALES = ((0.3, 'castle_step.wav'), (1.7, 'intro_scrape.wav'), (3.2, 'intro_pull.wav'), (4.7, 'land.wav'), (6.5, 'ui_confirm.wav'))

# --- cinematicas/word_entry_scene.py ---
# Duración total de la cinemática de entrada, en segundos.
WORD_ENTRADA_ESCENA_ENTRADA_DURACION = 11.5
# Instantes absolutos y sonidos de la entrada, en segundos.
WORD_ENTRADA_ESCENA_ENTRADA_SENALES = ((0.3, 'ui_confirm.wav'), (2.2, 'castle_step.wav'), (3.6, 'castle_signal.wav'), (4.2, 'intro_scrape.wav'), (5.3, 'land.wav'), (6.6, 'offline_charge.wav'), (8.6, 'ui_back.wav'), (10.7, 'ui_move.wav'))

# --- enemigos/correction_mark.py ---
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
CORRECCION_MARCA_TAMANO = (8, 6)
# Segundos antes de que desaparezca el proyectil.
CORRECCION_MARCA_PERSISTENCIA = 5

# --- enemigos/correction_stamp.py ---
# True impide el daño directo normal; los jefes de puzzle usan su mecánica especial.
CORRECCION_SELLO_INVULNERABLE = True
# Duración del aviso previo a un ataque, en segundos; mayor = más tiempo para reaccionar.
CORRECCION_SELLO_ADVERTENCIA = 1.0
# Segundos durante los que el sello de corrección puede hacer daño.
CORRECCION_SELLO_ACTIVO = 0.45
# Descanso entre ataques, en segundos.
CORRECCION_SELLO_DESCANSO = 1.4

# --- escena.py ---
# Identificador de la pista musical; debe existir en el catálogo de recursos.
WORD_ESCENA_JEFE_MUSICA = 'word_boss.wav'
# Espera antes de volver a utilizar la acción, en segundos.
WORD_ESCENA_ELECCION_RECARGA = 0.35

# --- jefes/autocorrector.py ---
# Nombre mostrado en la barra del jefe.
AUTOCORRECTOR_NOMBRE = 'El Autocorrector'
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
AUTOCORRECTOR_TAMANO = (48, 48)
# True impide el daño directo normal; los jefes de puzzle usan su mecánica especial.
AUTOCORRECTOR_INVULNERABLE = True
# Pausa inicial o entre ataques, en segundos.
AUTOCORRECTOR_REPOSO = 1.4
# Duración de lanzamiento del ataque, en segundos.
AUTOCORRECTOR_LANZAMIENTO = 0.5
# Duración del aturdimiento, en segundos.
AUTOCORRECTOR_TAMBALEO = 0.8
# Opciones de cada ronda del puzzle; conservar la correspondencia con los índices de respuesta.
AUTOCORRECTOR_OPCIONES = (('GUARDAR', 'GUARRDAR', 'COPIAR'), ('ARCHIVO', 'CARPETA', 'ARCHIIVO'), ('ERROOR', 'MEMORIA', 'ERROR'), ('PROCESO', 'SISSTEMA', 'SISTEMA'), ('DOCUMENTO', 'DOCUMENTAL', 'DOCUMNETO'))
# Índice de la errata correcta de cada ronda, empezando en 0.
AUTOCORRECTOR_ERRATAS = (1, 2, 0, 1, 2)

# --- Daño de enemigos, jefes y peligros ---
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
CORRECCION_MARCA_DANO = s.DANO_ENEMIGOS
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
CORRECCION_SELLO_DANO = s.DANO_ENEMIGOS
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
AUTOCORRECTOR_DANO = s.DANO_ENEMIGOS

# --- Pix en este nivel (se multiplican por los ajustes generales) ---
