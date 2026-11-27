"""AJUSTES DE YOUTUBE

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
FANTASMA_PESTANA_VIDA = 3

# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva. Valor de
# referencia: 1.
VIDEO_FANTASMA_DANO = s.DANO_ENEMIGOS

# Duración del aviso previo al ataque, en segundos.
FANTASMA_PESTANA_AVISO_TIEMPO = 1.2

# Segundos máximos de reserva para pausar el vídeo.
VIDEO_REPRODUCCION_CAPACIDAD = 3.0

# Velocidad de movimiento, en píxeles por segundo.
CARGA_VELOCIDAD = 12

# ==================== AJUSTES AVANZADOS ====================


# --- arte/video_enemy_art.py ---
# Alturas; medidas en píxeles del juego.
VIDEO_ENEMIGO_ARTE_ALTURAS = (26, 32)

# --- arte/video_playback.py ---
# Segundos de reserva recuperados por segundo en una zona segura.
VIDEO_REPRODUCCION_REGENERACION = 0.65
# Reserva mínima en segundos para iniciar una pausa del vídeo.
VIDEO_REPRODUCCION_MINIMO_INICIO = 0.4
# Espera antes de volver a utilizar la acción, en segundos.
VIDEO_REPRODUCCION_RECARGA = 0.6

# --- cinematicas/ghost_intro_scene.py ---
# Duración total de la cinemática de entrada, en segundos.
FANTASMA_INTRODUCCION_ESCENA_ENTRADA_DURACION = 11.0
# Instantes absolutos y sonidos de la entrada, en segundos.
FANTASMA_INTRODUCCION_ESCENA_ENTRADA_SENALES = ((0.4, 'castle_signal.wav'), (2.4, 'intro_click.wav'), (3.5, 'intro_click.wav'), (4.6, 'intro_click.wav'), (6.0, 'offline_charge.wav'), (7.8, 'ui_confirm.wav'))

# --- cinematicas/video_cinematic_scene.py ---
# Duraciones por tipo de cinemática, en segundos.
VIDEO_CINEMATICA_ESCENA_DURACIONES = {'entry': 8.5, 'boss': 10.5, 'defeat': 9.0}
# Instantes absolutos en segundos y sonidos sincronizados con la cinemática.
VIDEO_CINEMATICA_ESCENA_SENALES = ((0.3, 'intro_click.wav'), (2.7, 'castle_signal.wav'), (5.4, 'intro_scrape.wav'), (7.5, 'checkpoint.wav'))

# --- enemigos/buffer.py ---
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
CARGA_TAMANO = (18, 22)
# Vida inicial; cantidad de daño necesario para derrotar al enemigo o jefe.
CARGA_VIDA = 2
# Velocidad del dash, en píxeles por segundo.
CARGA_IMPULSO_VELOCIDAD = 72
# Duración del aviso previo a un ataque, en segundos; mayor = más tiempo para reaccionar.
CARGA_ADVERTENCIA = 0.85
# Duración de la fase de ataque, en segundos.
CARGA_ATAQUE = 0.32
# Descanso o vulnerabilidad tras un ataque, en segundos.
CARGA_RECUPERACION = 1.1
# Alcance; medidas en píxeles del juego.
CARGA_ALCANCE = 90

# --- enemigos/intrusive_window.py ---
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
INTRUSIVA_VENTANA_TAMANO = (40, 28)
# Vida inicial; cantidad de daño necesario para derrotar al enemigo o jefe.
INTRUSIVA_VENTANA_VIDA = 2
# Descanso entre ataques, en segundos.
INTRUSIVA_VENTANA_DESCANSO = 2.4
# Duración del aviso previo a un ataque, en segundos; mayor = más tiempo para reaccionar.
INTRUSIVA_VENTANA_ADVERTENCIA = 1.0
# Duración de la fase de ataque, en segundos.
INTRUSIVA_VENTANA_ATAQUE = 0.35
# Descanso o vulnerabilidad tras un ataque, en segundos.
INTRUSIVA_VENTANA_RECUPERACION = 1.2
# Alcance y; medidas en píxeles del juego.
INTRUSIVA_VENTANA_RANGO_Y = 100

# --- jefes/ghost_tab.py ---
# Nombre mostrado en la barra del jefe.
FANTASMA_PESTANA_NOMBRE = 'La Pestaña Fantasma'
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
FANTASMA_PESTANA_TAMANO = (36, 36)
# Duración de la fase de ataque, en segundos.
FANTASMA_PESTANA_ATAQUE_TIEMPO = 0.4
# Listen tiempo; valor en segundos.
FANTASMA_PESTANA_ESCUCHA_TIEMPO = 2.0
# Muted tiempo; valor en segundos.
FANTASMA_PESTANA_SILENCIADO_TIEMPO = 2.2

# --- Daño de enemigos, jefes y peligros ---
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
CARGA_DANO = s.DANO_ENEMIGOS
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
INTRUSIVA_VENTANA_DANO = s.DANO_ENEMIGOS
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
FANTASMA_PESTANA_DANO = s.DANO_ENEMIGOS

# --- Pix en este nivel (se multiplican por los ajustes generales) ---
