"""AJUSTES DE BASTIDORES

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
BORRADOR_DRON_VIDA = 2

# Impulso vertical de los rebotes, en píxeles por segundo; más negativo = más alto.
BASTIDORES_ESCENA_REBOTE_VELOCIDAD = -440

# Velocidad de avance del borrado del escenario, en píxeles por segundo.
BASTIDORES_ESCENA_VACIO_VELOCIDAD = 48

# Segundos antes de que se desmorone una plataforma frágil.
BASTIDORES_ESCENA_DERRUMBE_ESPERA = 0.85

# ==================== AJUSTES AVANZADOS ====================


# --- enemigos/eraser_drone.py ---
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
BORRADOR_DRON_TAMANO = (20, 16)
# Duración del aviso previo al ataque, en segundos.
BORRADOR_DRON_AVISO_TIEMPO = 0.85
# Picado tiempo; valor en segundos.
BORRADOR_DRON_PICADO_TIEMPO = 0.4
# Descanso entre ataques, en segundos.
BORRADOR_DRON_DESCANSO_TIEMPO = 1.1
# Distancia de detección de Pix, en píxeles del juego.
BORRADOR_DRON_VISION = 150

# --- escena.py ---
# Separación inicial del borrado respecto a Pix, en píxeles del juego.
BASTIDORES_ESCENA_VACIO_MARGEN = 220
# Distancia de ajuste al reaparecer, en píxeles del juego.
BASTIDORES_ESCENA_REAPARICION_AJUSTE_INMEDIATO = 64

# --- Daño de enemigos, jefes y peligros ---
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
BORRADOR_DRON_DANO = s.DANO_ENEMIGOS
# Daño de los peligros propios de este nivel, en corazones.
BASTIDORES_ESCENA_PELIGRO_DANO = s.PELIGRO_DANO

# --- Pix en este nivel (se multiplican por los ajustes generales) ---
