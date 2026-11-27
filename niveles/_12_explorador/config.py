"""AJUSTES DE EXPLORADOR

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
INDEXADOR_VIDA = 3

# Velocidad base de embestida, en píxeles por segundo; se suma el incremento de cada fase.
INDEXADOR_EMBESTIDA_VELOCIDAD = 180

# Segundos de aviso antes de embestir.
INDEXADOR_ADVERTENCIA_TIEMPO = 1.2

# Vida inicial; cantidad de daño necesario para derrotar al enemigo o jefe.
RECOLECTOR_VIDA = 2

# ==================== AJUSTES AVANZADOS ====================

# --- Ritmo del Indexador ---
# Segundos de espera antes de que el jefe inicie una persecución por su cuenta.
INDEXADOR_REPOSO_TIEMPO = 3.5
# Incremento de velocidad por fase, en píxeles por segundo.
INDEXADOR_FASE_VELOCIDAD = 25
# Segundos que permanece vulnerable al atascarse con una referencia huérfana.
INDEXADOR_VULNERABLE_TIEMPO = 4.0
# Segundos de recuperación cuando no queda atascado.
INDEXADOR_RECUPERACION_TIEMPO = 0.8


# --- cinematicas/explorer_cinematic_scene.py ---
# Instantes absolutos y sonidos de la entrada, en segundos.
EXPLORADOR_CINEMATICA_ESCENA_ENTRADA_SENALES = ((0.3, 'ui_confirm.wav'), (2.4, 'intro_scrape.wav'), (4.6, 'checkpoint.wav'), (6.8, 'land.wav'))

# --- enemigos/collector.py ---
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
RECOLECTOR_TAMANO = (20, 22)
# Velocidad de movimiento, en píxeles por segundo.
RECOLECTOR_PATRULLA_VELOCIDAD = 20
# Velocidad de movimiento, en píxeles por segundo.
RECOLECTOR_PERSECUCION_VELOCIDAD = 42
# Distancia de detección de Pix, en píxeles del juego.
RECOLECTOR_VISION = 156
# Scan tiempo; valor en segundos.
RECOLECTOR_ESCANEO_TIEMPO = 0.8
# Duración del aviso previo al ataque, en segundos.
RECOLECTOR_AVISO_TIEMPO = 0.45
# Duración de la fase de ataque, en segundos.
RECOLECTOR_ATAQUE_TIEMPO = 0.22
# Descanso o vulnerabilidad tras un ataque, en segundos.
RECOLECTOR_RECUPERACION_TIEMPO = 0.75

# --- jefes/indexador.py ---
# Nombre mostrado en la barra del jefe.
INDEXADOR_NOMBRE = 'EL INDEXADOR'
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
INDEXADOR_TAMANO = (38, 48)

# --- Daño de enemigos, jefes y peligros ---
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
RECOLECTOR_DANO = s.DANO_ENEMIGOS
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
INDEXADOR_DANO = s.DANO_ENEMIGOS

# --- Pix en este nivel (se multiplican por los ajustes generales) ---
