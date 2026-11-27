"""AJUSTES DE BLOC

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
# referencia: 1.
LETRA_VIDA = s.LETRA_VIDA

# Factor aplicado incluso si el mapa indica su propia velocidad de borrado: 0.5 mitad, 2 doble.
MULTIPLICADOR_VELOCIDAD_PERSEGUIDORES = 1.0

# Daño del borrado que persigue a Pix en el Bloc, en corazones. Valor de referencia: 2.
PERSEGUIDOR_DANO = s.PERSEGUIDOR_DANO

# Vida inicial; cantidad de daño necesario para derrotar al enemigo o jefe.
SUPRESOR_VIDA = 4

# Velocidad de caminata, en píxeles por segundo.
SUPRESOR_CAMINAR_VELOCIDAD = 26

# ==================== AJUSTES AVANZADOS ====================

# --- Aparición y ritmo del Supresor ---
# Pausa inicial del jefe, en segundos.
SUPRESOR_INICIAL_ESPERA = 1.0
# Velocidad máxima y aceleración de su caída desde arriba, en píxeles por segundo y píxeles
# por segundo al cuadrado.
SUPRESOR_CAIDA_VELOCIDAD = 220
# Aceleración de la caída de aparición, en píxeles por segundo al cuadrado.
SUPRESOR_CAIDA_ACELERACION = 500
# Segundos de aterrizaje, giro, aviso, recuperación y espera entre golpes.
SUPRESOR_ATERRIZAJE_TIEMPO = 0.45
# Duración del giro hacia Pix, en segundos.
SUPRESOR_GIRO_TIEMPO = 0.16
# Tiempo de aviso antes de golpear, en segundos.
SUPRESOR_ADVERTENCIA_TIEMPO = 0.85
# Tiempo vulnerable después de golpear, en segundos.
SUPRESOR_RECUPERACION_TIEMPO = 1.4
# Descanso habitual entre golpes, en segundos.
SUPRESOR_REPOSO_TIEMPO = 0.9
# Descanso después de girar, en segundos.
SUPRESOR_REPOSO_TRAS_GIRO = 0.75
# Segundos que queda aturdido después de recibir un golpe.
SUPRESOR_HERIDA_TIEMPO = 0.24
# Distancias mínima y máxima deseadas respecto a Pix, en píxeles del juego.
SUPRESOR_MINIMO_DISTANCIA = 44
# Distancia por encima de la cual camina hacia Pix, en píxeles del juego.
SUPRESOR_MAXIMO_DISTANCIA = 62
# Fin de la ventana de daño del borrador, en segundos desde el inicio del ataque.
SUPRESOR_IMPACTO_FIN = 0.30


# --- Predeterminados heredados de settings.py ---
# Velocidad de borrado por defecto, en píxeles por segundo, solo para mapas sin propiedad
# speed. Para ajustar el mapa actual usa MULTIPLICADOR_VELOCIDAD_PERSEGUIDORES.
PERSEGUIDOR_VELOCIDAD = s.PERSEGUIDOR_VELOCIDAD
# Impulso horizontal y vertical de las letras, en píxeles por segundo; vertical negativo
# significa hacia arriba.
LETRA_SALTITO = s.LETRA_SALTITO
# Tiempo entre saltos de las letras, en segundos.
LETRA_SALTITO_INTERVALO = s.LETRA_SALTITO_INTERVALO

# --- arte/letter_art.py ---
# Altura; medidas en píxeles del juego.
LETRA_ARTE_ALTO = 16

# --- cinematicas/notepad_cinematic_scene.py ---
# Duración total de la cinemática de entrada, en segundos.
BLOC_CINEMATICA_ESCENA_ENTRADA_DURACION = 8.5
# Duración de la cinemática de finalización o derrota, en segundos.
BLOC_CINEMATICA_ESCENA_GUARDADO_DURACION = 9.0
# Duración total de la cinemática de salida, en segundos.
BLOC_CINEMATICA_ESCENA_SALIDA_DURACION = 1.8
# Instantes absolutos y sonidos de la entrada, en segundos.
BLOC_CINEMATICA_ESCENA_ENTRADA_SENALES = ((0.3, 'ui_confirm.wav'), (2.1, 'intro_scrape.wav'), (4.8, 'intro_click.wav'), (7.4, 'land.wav'))
# Instantes absolutos y sonidos de la finalización, en segundos.
BLOC_CINEMATICA_ESCENA_GUARDADO_SENALES = ((0.4, 'ui_confirm.wav'), (2.8, 'intro_click.wav'), (3.1, 'checkpoint.wav'), (6.1, 'intro_click.wav'))
# Instantes absolutos y sonidos de la salida, en segundos.
BLOC_CINEMATICA_ESCENA_SALIDA_SENALES = ((0.2, 'ui_back.wav'),)

# --- enemigos/loose_letter.py ---
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
SUELTOS_LETRA_TAMANO = (10, 12)
# Derrota tiempo; valor en segundos.
SUELTOS_LETRA_DERROTA_TIEMPO = 0.36

# --- jefes/supressor.py ---
# Velocidad de movimiento, en píxeles por segundo.
TINTA_PROYECTIL_VELOCIDAD = 85
# Nombre mostrado en la barra del jefe.
SUPRESOR_NOMBRE = 'El Supresor'
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
SUPRESOR_TAMANO = (32, 32)
# Duración de la fase de ataque, en segundos.
SUPRESOR_ATAQUE_TIEMPO = 0.36
# Instante del impacto dentro del ataque, en segundos.
SUPRESOR_IMPACTO_INSTANTE = 0.16

# --- Daño de enemigos, jefes y peligros ---
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
SUELTOS_LETRA_DANO = s.DANO_ENEMIGOS
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
TINTA_PROYECTIL_DANO = s.DANO_ENEMIGOS
# Daño de contacto y ataques de esta entidad, en corazones; 0 la vuelve inofensiva.
SUPRESOR_DANO = s.DANO_ENEMIGOS

# --- Pix en este nivel (se multiplican por los ajustes generales) ---
