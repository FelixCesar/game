"""AJUSTES DE MAZMORRA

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
SELLO_CUSTODIO_VIDA = 2

# Velocidad de movimiento, en píxeles por segundo.
SELLO_CUSTODIO_VELOCIDAD = 24

# Segundos que permanece el eco de Pix; atrae al carcelero y mantiene el sello. Valor de
# referencia: 4.0.
ECO_TIEMPO = s.CAMPANA_ECO_TIEMPO

# ==================== AJUSTES AVANZADOS ====================

# --- Mecánica de los sellos ---
# Margen de interacción con los sellos, en píxeles del juego.
NODO_ALCANCE = s.CAMPANA_NODO_ALCANCE


# --- enemigos/seal_warden.py ---
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
SELLO_CUSTODIO_TAMANO = (18, 24)
# Distancia de detección de Pix, en píxeles del juego.
SELLO_CUSTODIO_VISION = 160
# Duración del aviso previo al ataque, en segundos.
SELLO_CUSTODIO_AVISO_TIEMPO = 0.85
# Golpe tiempo; valor en segundos.
SELLO_CUSTODIO_GOLPE_TIEMPO = 0.35
# Descanso entre ataques, en segundos.
SELLO_CUSTODIO_DESCANSO_TIEMPO = 1.1

# --- Daño de enemigos, jefes y peligros ---
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
SELLO_CUSTODIO_DANO = s.DANO_ENEMIGOS

# --- Pix en este nivel (se multiplican por los ajustes generales) ---
