"""AJUSTES DE WHATSAPP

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
CONVERSACION_GRUPO_VIDA = 3

# Duración del aviso previo a un ataque, en segundos; mayor = más tiempo para reaccionar.
CONVERSACION_GRUPO_ADVERTENCIA = 1.2

# Descanso entre ataques, en segundos.
CONVERSACION_GRUPO_DESCANSO = 3.2

# Velocidad de caminata, en píxeles por segundo.
REENVIADOR_CAMINAR_VELOCIDAD = 12

# ==================== AJUSTES AVANZADOS ====================


# --- arte/chat_enemy_art.py ---
# Alturas; medidas en píxeles del juego.
CHAT_ENEMIGO_ARTE_ALTURAS = (25, 28)

# --- arte/voice_wave.py ---
# Velocidad de movimiento, en píxeles por segundo.
VOZ_ONDA_VELOCIDAD = 95.0
# Altura; medidas en píxeles del juego.
VOZ_ONDA_ALTO = 12

# --- cinematicas/chat_cinematic_scene.py ---
# Duraciones por tipo de cinemática, en segundos.
CHAT_CINEMATICA_ESCENA_DURACIONES = {'entry': 8.0, 'discovery': 10.0, 'boss': 8.0, 'defeat': 9.0, 'exit': 4.5}
# Instantes absolutos en segundos y sonidos sincronizados con la cinemática.
CHAT_CINEMATICA_ESCENA_SENALES = {'entry': ((0.3, 'ui_confirm.wav'), (2.6, 'intro_click.wav'), (5.4, 'intro_scrape.wav'), (7.3, 'land.wav')), 'discovery': ((0.4, 'intro_click.wav'), (2.8, 'checkpoint.wav'), (6.2, 'ui_back.wav')), 'boss': ((0.4, 'intro_scrape.wav'), (3.0, 'castle_signal.wav'), (5.5, 'offline_charge.wav'), (7.2, 'land.wav')), 'defeat': ((0.2, 'shatter.wav'), (2.8, 'intro_scrape.wav'), (5.8, 'checkpoint.wav')), 'exit': ((0.2, 'intro_click.wav'), (2.5, 'ui_back.wav'))}

# --- cinematicas/family_intro_scene.py ---
# Duración total de la cinemática de entrada, en segundos.
FAMILIA_INTRODUCCION_ESCENA_ENTRADA_DURACION = 11.0
# Instantes absolutos y sonidos de la entrada, en segundos.
FAMILIA_INTRODUCCION_ESCENA_ENTRADA_SENALES = ((0.35, 'intro_click.wav'), (2.1, 'ui_move.wav'), (3.3, 'castle_signal.wav'), (4.5, 'offline_charge.wav'), (6.2, 'guardian_stamp.wav'), (7.6, 'ui_confirm.wav'))

# --- enemigos/forwarder.py ---
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
REENVIADOR_TAMANO = (16, 22)
# Vida inicial; cantidad de daño necesario para derrotar al enemigo o jefe.
REENVIADOR_VIDA = 2
# Número máximo de copias de un mensaje que puede crear este enemigo.
REENVIADOR_MAXIMO_COPIAS = 2
# Idle tiempo; valor en segundos.
REENVIADOR_REPOSO_TIEMPO = 1.8
# Aviso tiempo; valor en segundos.
REENVIADOR_ADVERTENCIA_TIEMPO = 0.8
# Split tiempo; valor en segundos.
REENVIADOR_SEPARACION_TIEMPO = 0.3
# Duración del dash, en segundos.
REENVIADOR_IMPULSO_TIEMPO = 0.4
# Descanso o vulnerabilidad tras un ataque, en segundos.
REENVIADOR_RECUPERACION_TIEMPO = 1.0
# Velocidad del dash, en píxeles por segundo.
REENVIADOR_IMPULSO_VELOCIDAD = 80
# Alcance y; medidas en píxeles del juego.
REENVIADOR_RANGO_Y = 100

# --- enemigos/voice_note.py ---
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
VOZ_NOTA_TAMANO = (18, 24)
# Vida inicial; cantidad de daño necesario para derrotar al enemigo o jefe.
VOZ_NOTA_VIDA = 2

# --- escena.py ---
# Margen horizontal y vertical para interactuar, en píxeles del juego.
WHATSAPP_APLICACION_ESCENA_INTERACCION_ALCANCE = (36, 20)
# Distancia máxima para escuchar una nota de voz, en píxeles del juego.
WHATSAPP_APLICACION_ESCENA_AUDICION_RANGO = 150

# --- jefes/conversation_group.py ---
# Nombre mostrado en la barra del jefe.
CONVERSACION_GRUPO_NOMBRE = 'EL GRUPO FAMILIAR'
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
CONVERSACION_GRUPO_TAMANO = (40, 46)
# Duración de la fase de ataque, en segundos.
CONVERSACION_GRUPO_ATAQUE = 0.65
# Apertura tiempo; valor en segundos.
CONVERSACION_GRUPO_APERTURA_TIEMPO = 4.5
# Velocidad de movimiento, en píxeles por segundo.
CONVERSACION_GRUPO_DERIVA_VELOCIDAD = 16
# Pregunta original que se muestra en cada ronda del jefe.
CONVERSACION_GRUPO_SOLICITUDES = ('Luz · 23:11: ¿Qué dejé encendido?', 'Mara · 23:09: ¿Quién eres fuera de NULL?', 'Luz · 23:12: Mi voz… completa, sin recortes.')
# IDs de las tarjetas de cada ronda; deben corresponder a las respuestas del mapa de
# conversaciones.
CONVERSACION_GRUPO_TARJETAS = (('lamp', 'copy_lamp', 'copy_name'), ('copy_voice', 'name', 'copy_name'), ('copy_lamp', 'copy_voice', 'voice'))

# --- jefes/family_group.py ---
# Nombre mostrado en la barra del jefe.
FAMILIA_GRUPO_NOMBRE = 'El Grupo Familiar'
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
FAMILIA_GRUPO_TAMANO = (36, 36)
# Vida inicial; cantidad de daño necesario para derrotar al enemigo o jefe.
FAMILIA_GRUPO_VIDA = 6
# Duración del aviso previo al ataque, en segundos.
FAMILIA_GRUPO_AVISO_TIEMPO = 1.1
# Duración de la fase de ataque, en segundos.
FAMILIA_GRUPO_ATAQUE_TIEMPO = 0.45
# Descanso entre ataques, en segundos.
FAMILIA_GRUPO_DESCANSO_TIEMPO = 1.5
# Verified tiempo; valor en segundos.
FAMILIA_GRUPO_VERIFICADO_TIEMPO = 2.4
# Golpes que permite un mensaje original antes de volver a cerrar la defensa del jefe.
FAMILIA_GRUPO_GOLPES_POR_ORIGINAL = 2

# --- Daño de enemigos, jefes y peligros ---
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
REENVIADOR_DANO = s.DANO_ENEMIGOS
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
VOZ_NOTA_DANO = s.DANO_ENEMIGOS
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
CONVERSACION_GRUPO_DANO = s.DANO_ENEMIGOS
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
FAMILIA_GRUPO_DANO = s.DANO_ENEMIGOS
# Daño de los peligros propios de este nivel, en corazones.
WHATSAPP_APLICACION_ESCENA_PELIGRO_DANO = s.PELIGRO_DANO

# --- Pix en este nivel (se multiplican por los ajustes generales) ---
