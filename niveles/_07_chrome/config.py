"""AJUSTES DE CHROME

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

# Velocidad inicial y final del recorrido automático, en píxeles por segundo. Valor de
# referencia: (100, 160).
SIN_CONEXION_DESPLAZAMIENTO_VELOCIDAD = s.SIN_CONEXION_DESPLAZAMIENTO_VELOCIDAD

# Duración del recorrido automático de Chrome, en segundos. Valor de referencia: 90.
SIN_CONEXION_AVANCE_AUTOMATICO_TIEMPO = s.SIN_CONEXION_AVANCE_AUTOMATICO_TIEMPO

# Vida del dinosaurio; cada antena activada elimina una unidad. Si se cambia, revisar las
# antenas del mapa. Valor de referencia: 3.
DINOSAURIO_VIDA = s.DINOSAURIO_VIDA

# Velocidad de movimiento, en píxeles por segundo. Valor de referencia: 220.
DINOSAURIO_EMBESTIDA_VELOCIDAD = s.DINOSAURIO_EMBESTIDA_VELOCIDAD

# Golpes necesarios para activar una antena. Valor de referencia: 3.
ANTENA_GOLPES = s.ANTENA_GOLPES

# ==================== AJUSTES AVANZADOS ====================


# --- Predeterminados heredados de settings.py ---
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
ANTENA_TAMANO = s.ANTENA_TAMANO
# Segundos antes de que desaparezca un cactus arrojado por el dinosaurio.
CACTUS_PERSISTENCIA = s.CACTUS_PERSISTENCIA
# Distancia entre los cactus que deja caer el dinosaurio, en píxeles.
DINOSAURIO_CACTUS_DISPERSION = s.DINOSAURIO_CACTUS_DISPERSION
# Duración de la embestida del dinosaurio, en segundos.
DINOSAURIO_EMBESTIDA_TIEMPO = s.DINOSAURIO_EMBESTIDA_TIEMPO
# Segundos de descanso entre ataques del dinosaurio en fase 1 y fase 2.
DINOSAURIO_REPOSO = s.DINOSAURIO_REPOSO
# Impulso vertical del salto, en píxeles por segundo. Es negativo: -400 sube más que -300.
DINOSAURIO_SALTO_VELOCIDAD = s.DINOSAURIO_SALTO_VELOCIDAD
# Duración del rugido del dinosaurio, en segundos.
DINOSAURIO_RUGIDO_TIEMPO = s.DINOSAURIO_RUGIDO_TIEMPO
# Segundos de aviso antes de la embestida del dinosaurio.
DINOSAURIO_AVISO = s.DINOSAURIO_AVISO
# Segundos antes de que desaparezca un pterodáctilo.
PTERODACTILO_PERSISTENCIA = s.PTERODACTILO_PERSISTENCIA
# Velocidad de movimiento, en píxeles por segundo.
PTERODACTILO_VELOCIDAD = s.PTERODACTILO_VELOCIDAD
# Distancia horizontal de detección a la que se activa un pterodáctilo, en píxeles.
PTERODACTILO_ACTIVACION = s.PTERODACTILO_ACTIVACION

# --- arte/offline_art.py ---
# Bird anchura; medidas en píxeles del juego.
SIN_CONEXION_ARTE_AVE_ANCHO = 28

# --- cinematicas/offline_ending_scene.py ---
# Duración total de la cinemática de salida, en segundos.
SIN_CONEXION_CIERRE_ESCENA_SALIDA_DURACION = 11.2
# Instantes absolutos y sonidos de la salida, en segundos.
SIN_CONEXION_CIERRE_ESCENA_SALIDA_SENALES = ((0.2, 'castle_signal.wav'), (1.7, 'offline_roar.wav'), (2.7, 'shatter.wav'), (4.8, 'checkpoint.wav'), (7.3, 'intro_click.wav'), (8.9, 'land.wav'))

# --- cinematicas/offline_entry_scene.py ---
# Duración total de la cinemática de entrada, en segundos.
SIN_CONEXION_ENTRADA_ESCENA_ENTRADA_DURACION = 9.5
# Instantes absolutos y sonidos de la entrada, en segundos.
SIN_CONEXION_ENTRADA_ESCENA_ENTRADA_SENALES = ((0.3, 'ui_confirm.wav'), (2.2, 'castle_signal.wav'), (3.1, 'castle_step.wav'), (4.2, 'castle_step.wav'), (6, 'intro_scrape.wav'), (8.3, 'ui_move.wav'))

# --- enemigos/cactus.py ---
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
CACTUS_TAMANO = (12, 16)
# True impide el daño directo normal; los jefes de puzzle usan su mecánica especial.
CACTUS_INVULNERABLE = True

# --- enemigos/pterodactyl.py ---
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
PTERODACTILO_TAMANO = (14, 10)

# --- escena.py ---
# Tamaño del texto de conexión, en píxeles.
ESCENA_SIN_CONEXION_FUENTE = 20
# Escala del dinosaurio decorativo del fondo; 1.0 equivale a su tamaño base.
ESCENA_FONDO_DINOSAURIO_ESCALA = 0.5
# Posición horizontal del dinosaurio del fondo, en píxeles del juego.
ESCENA_FONDO_DINOSAURIO_X = 12
# Identificador de la pista musical; debe existir en el catálogo de recursos.
SIN_CONEXION_ESCENA_JEFE_MUSICA = 'offline_boss.wav'

# --- jefes/chrome_dino.py ---
# Aviso parpadeo; valor en segundos.
CHROME_DINOSAURIO_AVISO_PARPADEO = 0.08
# Cactus caída altura; medidas en píxeles del juego.
CHROME_DINOSAURIO_CACTUS_DESCENSO_ALTO = 120
# Separación horizontal con la que aparece un pterodáctilo, en píxeles.
CHROME_DINOSAURIO_PTERODACTILO_APARICION_DISTANCIA_X = 240
# Desplazamientos verticales de las rutas de pterodáctilos, en píxeles.
CHROME_DINOSAURIO_PTERODACTILO_FILAS = (-40, -8)
# Ancho y alto del indicador de antena, en píxeles.
CHROME_DINOSAURIO_SENAL_BARRA = (6, 4)
# Nombre mostrado en la barra del jefe.
CHROME_DINOSAURIO_NOMBRE = 'Dinosaurio de Chrome'
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
CHROME_DINOSAURIO_TAMANO = (40, 48)
# True impide el daño directo normal; los jefes de puzzle usan su mecánica especial.
CHROME_DINOSAURIO_INVULNERABLE = True

# --- Daño de enemigos, jefes y peligros ---
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
CACTUS_DANO = s.DANO_ENEMIGOS
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
PTERODACTILO_DANO = s.DANO_ENEMIGOS
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
CHROME_DINOSAURIO_DANO = s.DANO_ENEMIGOS

# --- Pix en este nivel (se multiplican por los ajustes generales) ---
