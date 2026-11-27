"""AJUSTES DE CASTILLO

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

# Vida inicial; cantidad de daño necesario para derrotar al enemigo o jefe. Valor de
# referencia: 8.
GUARDIAN_VIDA = s.GUARDIAN_VIDA

# Velocidad de movimiento, en píxeles por segundo. Valor de referencia: 30.
GUARDIAN_VELOCIDAD = s.GUARDIAN_VELOCIDAD

# Vida inicial; cantidad de daño necesario para derrotar al enemigo o jefe. Valor de
# referencia: 2.
GUARDIA_VIDA = s.GUARDIA_VIDA

# Velocidad de movimiento, en píxeles por segundo. Valor de referencia: 35.
GUARDIA_VELOCIDAD = s.GUARDIA_VELOCIDAD

# Velocidad de movimiento, en píxeles por segundo. Valor de referencia: 140.
GUARDIA_EMBESTIDA_VELOCIDAD = s.GUARDIA_EMBESTIDA_VELOCIDAD

# ==================== AJUSTES AVANZADOS ====================


# --- Predeterminados heredados de settings.py ---
# Duración visual de la derrota del Guardián, en segundos; deja de bloquear al morir.
GUARDIAN_DERROTA_TIEMPO = s.GUARDIAN_DERROTA_TIEMPO
# Impulso vertical del salto, en píxeles por segundo. Es negativo: -400 sube más que -300.
GUARDIAN_SALTO_VELOCIDAD = s.GUARDIAN_SALTO_VELOCIDAD
# Vida restante que activa la segunda fase del Guardián; mantenerla por debajo de GUARDIAN_VIDA.
GUARDIAN_FASE2_VIDA = s.GUARDIAN_FASE2_VIDA
# Ancho y alto del área sólida del escudo del Guardián, en píxeles.
GUARDIAN_ESCUDO_TAMANO = s.GUARDIAN_ESCUDO_TAMANO
# Duración de cada intervalo con o sin escudo, en segundos.
GUARDIAN_ESCUDO_TIEMPO = s.GUARDIAN_ESCUDO_TIEMPO
# Ancho y alto de la colisión del tajo del Guardián, en píxeles.
GUARDIAN_TAJO_CAJA_COLISION = s.GUARDIAN_TAJO_CAJA_COLISION
# Segundos de espera entre tajos del Guardián; la segunda fase los acelera.
GUARDIAN_TAJO_INTERVALO = s.GUARDIAN_TAJO_INTERVALO
# Distancia máxima para que el Guardián inicie un tajo, en píxeles.
GUARDIAN_TAJO_RANGO = s.GUARDIAN_TAJO_RANGO
# Duración de la ventana de daño del tajo del Guardián, en segundos.
GUARDIAN_TAJO_TIEMPO = s.GUARDIAN_TAJO_TIEMPO
# Duración del aviso previo al tajo del Guardián, en segundos.
GUARDIAN_PREPARACION = s.GUARDIAN_PREPARACION
# Duración de la embestida del guardia, en segundos.
GUARDIA_EMBESTIDA_TIEMPO = s.GUARDIA_EMBESTIDA_TIEMPO
# Descanso entre ataques, en segundos.
GUARDIA_DESCANSO_TIEMPO = s.GUARDIA_DESCANSO_TIEMPO
# Distancia de detección de Pix, en píxeles del juego.
GUARDIA_VISION = s.GUARDIA_VISION
# Amplitud del movimiento de las antorchas, en píxeles.
ANTORCHA_AMPLITUD = s.ANTORCHA_AMPLITUD
# Ciclos por segundo del movimiento de las antorchas.
ANTORCHA_FRECUENCIA = s.ANTORCHA_FRECUENCIA

# --- cinematicas/castle_entry_scene.py ---
# Duración total de la cinemática, en segundos.
CASTILLO_ENTRADA_ESCENA_DURACION = 15.0
# Señal de alerta instante; valor en segundos.
CASTILLO_ENTRADA_ESCENA_ADVERTENCIA_INSTANTE = 5.2
# Detalle instante; valor en segundos.
CASTILLO_ENTRADA_ESCENA_DETALLE_INSTANTE = 6.4
# Alcance instante; valor en segundos.
CASTILLO_ENTRADA_ESCENA_ALCANCE_INSTANTE = 7.4
# Fallo instante; valor en segundos.
CASTILLO_ENTRADA_ESCENA_ERROR_INSTANTE = 8.2
# Fallo fin; valor en segundos.
CASTILLO_ENTRADA_ESCENA_ERROR_FIN = 9.4
# Detalle fin; valor en segundos.
CASTILLO_ENTRADA_ESCENA_DETALLE_FIN = 11.6
# Llegada instante; valor en segundos.
CASTILLO_ENTRADA_ESCENA_LLEGADA_INSTANTE = 12.8
# Instantes absolutos en segundos y sonidos sincronizados con la cinemática.
CASTILLO_ENTRADA_ESCENA_SENALES = ((0.8, 'castle_gate.wav'), (3.5, 'castle_step.wav'), (4.5, 'castle_step.wav'), (CASTILLO_ENTRADA_ESCENA_ADVERTENCIA_INSTANTE, 'castle_signal.wav'), (CASTILLO_ENTRADA_ESCENA_ERROR_INSTANTE, 'castle_signal.wav'), (8.4, 'lorem_armor.wav'))

# --- cinematicas/clip_discovery_scene.py ---
# Duración total de la cinemática de entrada, en segundos.
CLIP_DESCUBRIMIENTO_ESCENA_ENTRADA_DURACION = 12.5
# Instantes absolutos y sonidos de la entrada, en segundos.
CLIP_DESCUBRIMIENTO_ESCENA_ENTRADA_SENALES = ((0.4, 'castle_signal.wav'), (2, 'lorem_armor.wav'), (3.8, 'castle_step.wav'), (4.5, 'glitch_clip.wav'), (6.1, 'intro_scrape.wav'), (7.8, 'lorem_armor.wav'), (10, 'ui_confirm.wav'))

# --- cinematicas/guardian_defeat_scene.py ---
# Duración total de la cinemática, en segundos.
GUARDIAN_DERROTA_ESCENA_DURACION = 11.0
# Música instante; valor en segundos.
GUARDIAN_DERROTA_ESCENA_MUSICA_INSTANTE = GUARDIAN_DERROTA_ESCENA_DURACION + 1
# Instantes absolutos en segundos y sonidos sincronizados con la cinemática.
GUARDIAN_DERROTA_ESCENA_SENALES = ((0.55, 'guardian_stamp.wav'), (6.2, 'lorem_armor.wav'), (6.7, 'guardian_stamp.wav'), (8.1, 'castle_signal.wav'))

# --- cinematicas/guardian_intro_scene.py ---
# Duración total de la cinemática, en segundos.
GUARDIAN_INTRODUCCION_ESCENA_DURACION = 18.0
# Identificador de la pista musical; debe existir en el catálogo de recursos.
GUARDIAN_INTRODUCCION_ESCENA_MUSICA = 'guardian.wav'
# Música instante; valor en segundos.
GUARDIAN_INTRODUCCION_ESCENA_MUSICA_INSTANTE = 14.4
# Instantes absolutos en segundos y sonidos sincronizados con la cinemática.
GUARDIAN_INTRODUCCION_ESCENA_SENALES = ((0.5, 'castle_step.wav'), (1.4, 'castle_step.wav'), (1.8, 'guardian_stamp.wav'), (7.4, 'lorem_armor.wav'), (8.3, 'guardian_swing.wav'), (8.65, 'lorem_armor.wav'), (14.4, 'guardian_challenge.wav'))

# --- enemigos/missing_guard.py ---
# Tolerancia vertical para considerar a Pix en la misma fila que el guardia, en píxeles.
MAZMORRA_GUARDIA_MISMA_FILA = s.TAMANO_BALDOSA
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
MAZMORRA_GUARDIA_TAMANO = (14, 14)

# --- enemigos/torch.py ---
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
ANTORCHA_TAMANO = (10, 12)
# True impide el daño directo normal; los jefes de puzzle usan su mecánica especial.
ANTORCHA_INVULNERABLE = True

# --- jefes/test_guardian.py ---
# Windup parpadeo; valor en segundos.
PRUEBA_GUARDIAN_PREPARACION_PARPADEO = 0.05
# Distancia mínima a Pix antes de dejar de acercarse, en píxeles; evita temblores por contacto.
PRUEBA_GUARDIAN_CERCANIA_SUFICIENTE = 8
# Nombre mostrado en la barra del jefe.
PRUEBA_GUARDIAN_NOMBRE = 'Guardián de Prueba'
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
PRUEBA_GUARDIAN_TAMANO = (20, 26)

# --- Daño de enemigos, jefes y peligros ---
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
MAZMORRA_GUARDIA_DANO = s.DANO_ENEMIGOS
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
ANTORCHA_DANO = s.DANO_ENEMIGOS
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
PRUEBA_GUARDIAN_DANO = s.DANO_ENEMIGOS

# --- Pix en este nivel (se multiplican por los ajustes generales) ---
