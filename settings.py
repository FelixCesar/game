"""AJUSTES GENERALES DEL JUEGO

Edita un número de AJUSTES RÁPIDOS, guarda y vuelve a abrir JUGAR.bat.
Cada nivel tiene sus propios ajustes en niveles/<nombre>/config.py.
F5 recarga el mapa; para aplicar estos cambios debes reiniciar el juego.
El archivo EXE se actualiza volviendo a compilar.
"""
from pathlib import Path

# ==================== AJUSTES RÁPIDOS ====================

# Velocidad al caminar. Ejemplo: 55 más lento, 160 más rápido. Chrome se ajusta con el factor
# de abajo.
VELOCIDAD_CAMINAR = 110

# Velocidad de Pix: 1 normal, 0.5 mitad, 2 doble. Incluye la carrera automática de Chrome; el
# dash se ajusta aparte.
MULTIPLICADOR_VELOCIDAD_JUGADOR = 1.0

# Fuerza del salto. -400 sube más; -200 sube menos. El valor normal es -300.
FUERZA_SALTO = -300

# Gravedad. Un número mayor hace caer más rápido; uno menor hace caer más despacio.
GRAVEDAD = 900

# Corazones máximos de Pix. Debe ser un entero positivo.
VIDA_MAXIMA = 5

# Daño de la espada por golpe.
DANO_ESPADA = 1

# Daño general de los enemigos. Cada nivel puede poner su propio daño.
DANO_ENEMIGOS = 1

# Velocidad del dash, en píxeles por segundo.
VELOCIDAD_IMPULSO = 260

# Cuánto dura el dash, en segundos.
DURACION_IMPULSO = 0.15

# Rapidez de la animación de caminar; no cambia la velocidad con la que avanza Pix.
FOTOGRAMAS_ANIMACION = 10

# Volumen inicial de música: 0 silencio, 1 máximo. Las partidas existentes usan lo guardado en
# Opciones.
VOLUMEN_MUSICA = 0.7

# Volumen inicial de efectos: 0 silencio, 1 máximo. Las partidas existentes usan lo guardado
# en Opciones.
VOLUMEN_EFECTOS = 0.8

# ==================== AJUSTES AVANZADOS ====================















# --- General ---
# DEPURACION: True habilita herramientas de desarrollo. La distribución ejecutable lo desactiva.
DEPURACION = True
# TITULO: Título de la ventana del juego.
TITULO = "NULL"
# CARPETA_BASE: Ruta interna calculada desde este archivo; no depende de dónde se abra el juego.
CARPETA_BASE = Path(__file__).resolve().parent
# CARPETA_RECURSOS: Ruta interna calculada desde este archivo; no depende de dónde se abra el juego.
CARPETA_RECURSOS = CARPETA_BASE / "general" / "recursos"

# --- Pantalla ---
# ANCHO_INTERNO: Ancho de la resolución del juego. Cambiarlo requiere revisar mapas y
# presentación.
ANCHO_INTERNO = 480
# ALTO_INTERNO: Alto de la resolución del juego. Cambiarlo requiere revisar mapas y
# presentación.
ALTO_INTERNO = 270
# ESCALA_INICIAL: Escala inicial de la ventana respecto a la resolución interna.
ESCALA_INICIAL = 3
# PANTALLA_COMPLETA: True inicia en pantalla completa.
PANTALLA_COMPLETA = False
# FOTOGRAMAS_SEGUNDO: Límite de imágenes por segundo; la física utiliza tiempo transcurrido.
FOTOGRAMAS_SEGUNDO = 60
# PASO_TIEMPO_MAXIMO: Máximo paso de simulación en segundos; limita saltos de física cuando cae el
# rendimiento.
PASO_TIEMPO_MAXIMO = 1 / 30

# --- Mundo ---
# TAMANO_BALDOSA: Lado de cada tile, en píxeles del juego. Debe coincidir con los mapas TMX.
TAMANO_BALDOSA = 16
# ORDEN_NIVELES: Orden de los niveles iniciales; los enlaces de la campaña se definen en NIVELES
# y en los mapas.
ORDEN_NIVELES = ("level1", "level2")
# Respuesta de la cámara (1/s); mayor = sigue a Pix más rápido, menor = movimiento más suave.
SUAVIZADO_CAMARA = 8  # 1/s: cuánto se acerca la cámara a Pix por segundo
# Fotogramas por segundo de la animación de reposo.
REPOSO_ANIMACION_FOTOGRAMAS_SEGUNDO = 4  # Respiración de protagonistas; independiente del ritmo de caminar.
# Fracción de la velocidad de salto/caída que dispara el cambio de pose; valor sin unidades,
# entre 0 y 1.
AIRE_POSE_VELOCIDAD_FRACCION = 0.4  # Cambio de pose cerca del ápice o al acelerar la caída.

# --- Física de Pix ---
# CAJA_COLISION_JUGADOR: Ancho y alto de la colisión de Pix, en píxeles del juego; no cambia el tamaño
# del dibujo.
CAJA_COLISION_JUGADOR = (10, 14)
# Vida de enemigos que no declaran una vida propia (por ejemplo algunos proyectiles); entero
# positivo.
PREDETERMINADO_ENEMIGO_VIDA = 1
# ACELERACION_SUELO: Aceleración horizontal en el suelo, en píxeles por segundo al cuadrado. Mayor
# = alcanza antes la velocidad máxima.
ACELERACION_SUELO = 900
# DESACELERACION_SUELO: Frenado al soltar la dirección en el suelo, en píxeles por segundo al cuadrado.
DESACELERACION_SUELO = 1100
# ACELERACION_AIRE: Aceleración horizontal mientras Pix está en el aire, en píxeles por segundo al
# cuadrado.
ACELERACION_AIRE = 600
# VELOCIDAD_CAIDA_MAXIMA: Límite de velocidad de caída, en píxeles por segundo.
VELOCIDAD_CAIDA_MAXIMA = 300
# SALTO_CORTE_MULTIPLICADOR: Fracción de impulso conservada al soltar salto; entre 0 y 1.
SALTO_CORTE_MULTIPLICADOR = 0.45
# TOLERANCIA_SALTO_BORDE: Segundos en que aún se permite saltar después de abandonar un borde.
TOLERANCIA_SALTO_BORDE = 0.08
# TOLERANCIA_PULSACION_SALTO: Segundos durante los que se recuerda una pulsación de salto antes de aterrizar.
TOLERANCIA_PULSACION_SALTO = 0.10
# RECARGA_IMPULSO: Espera entre dashes, en segundos.
RECARGA_IMPULSO = 0.6
# IMPULSOS_AEREOS: Dashes permitidos antes de volver a tocar el suelo.
IMPULSOS_AEREOS = 1
# DESCENSO_ATRAVESAR_TIEMPO: Caída through tiempo; valor en segundos.
DESCENSO_ATRAVESAR_TIEMPO = 0.2  # ↓ + salto: tiempo ignorando plataformas de un sentido

# --- Combate ---
# ESPADA_CAJA_COLISION: Ancho y alto del alcance de la espada, en píxeles del juego.
ESPADA_CAJA_COLISION = (14, 10)
# ESPADA_ACTIVO_TIEMPO: Segundos durante los que cada golpe de espada puede hacer daño.
ESPADA_ACTIVO_TIEMPO = 0.12
# RECARGA_ATAQUE: Espera mínima entre ataques de Pix, en segundos.
RECARGA_ATAQUE = 0.30
# COMBO_MAXIMO: Número máximo de golpes encadenados.
COMBO_MAXIMO = 3
# COMBO_VENTANA: Segundos para enlazar el siguiente golpe del combo.
COMBO_VENTANA = 0.25
# RETROCESO: Impulso horizontal y vertical al recibir un golpe, en píxeles por segundo; Y
# negativo empuja hacia arriba.
RETROCESO = (120, -150)
# INVENCIBILIDAD_TIEMPO: Segundos de protección de Pix después de recibir daño.
INVENCIBILIDAD_TIEMPO = 1.0
# CAIDA_DANO: Corazones perdidos al caer fuera del mapa.
CAIDA_DANO = 1
# PELIGRO_DANO: Daño de pinchos y peligros comunes.
PELIGRO_DANO = 1
# HERIDA_TIEMPO: Hurt tiempo; valor en segundos.
HERIDA_TIEMPO = 0.25  # sin control tras el golpe
# PARPADEO_INTERVALO: Parpadeo intervalo; valor en segundos.
PARPADEO_INTERVALO = 0.1
# MUERTE_ESPERA: Death espera; valor en segundos.
MUERTE_ESPERA = 1.0  # animación de muerte antes de la ventana de error

# --- Valores generales de enemigos ---
# ENEMIGO_DESTELLO_TIEMPO: Enemy destello tiempo; valor en segundos.
ENEMIGO_DESTELLO_TIEMPO = 0.1
# Distancia de patrulla a cada lado del punto inicial, en píxeles; el mapa puede especificar
# otros límites.
PREDETERMINADO_PATRULLA = 3 * TAMANO_BALDOSA  # a cada lado si el mapa no da patrol_min/max
# Puntos de vida iniciales; usar un entero mayor que cero.
BABA_VIDA = 1
# Velocidad de movimiento, en píxeles por segundo.
BABA_VELOCIDAD = 30
# Fotogramas por segundo de esta animación; no cambia la velocidad física.
BABA_ANIMACION_FOTOGRAMAS_SEGUNDO = 6
# Segundos de la animación de derrota del slime.
BABA_DERROTA_TIEMPO = .30
# Puntos de vida iniciales; usar un entero mayor que cero.
MURCIELAGO_VIDA = 1
# Altura de la oscilación del murciélago, en píxeles.
MURCIELAGO_AMPLITUD = 8
# Frecuencia de la oscilación del murciélago, en ciclos por segundo.
MURCIELAGO_FRECUENCIA = 2.0
# Fotogramas por segundo de esta animación; no cambia la velocidad física.
MURCIELAGO_ANIMACION_FOTOGRAMAS_SEGUNDO = 8
# Distancia a la que el murciélago detecta a Pix, en píxeles.
MURCIELAGO_VISION = 80
# Velocidad de picado del murciélago hacia Pix, en píxeles por segundo.
MURCIELAGO_PICADO_VELOCIDAD = 70
# Puntos de vida iniciales; usar un entero mayor que cero.
GUARDIA_VIDA = 2
# Velocidad de movimiento, en píxeles por segundo.
GUARDIA_VELOCIDAD = 35
# Distancia de detección de Pix, en píxeles del juego.
GUARDIA_VISION = 5 * TAMANO_BALDOSA
# Velocidad de movimiento, en píxeles por segundo.
GUARDIA_EMBESTIDA_VELOCIDAD = 140
# Duración de la embestida del guardia, en segundos.
GUARDIA_EMBESTIDA_TIEMPO = 0.8
# Descanso entre ataques, en segundos.
GUARDIA_DESCANSO_TIEMPO = 1.0

# --- Pickups ---
# Altura de la oscilación de los objetos recogibles, en píxeles.
RECOGIBLE_OSCILACION_AMPLITUD = 2
# Velocidad angular de la oscilación de| los objetos recogibles, en radianes por segundo.
RECOGIBLE_OSCILACION_VELOCIDAD = 4.0
# Número de fragmentos que se pueden reunir por nivel.
FRAGMENTOS_POR_NIVEL = 3
# Amplitud del movimiento de las antorchas, en píxeles.
ANTORCHA_AMPLITUD = 24
# Ciclos por segundo del movimiento de las antorchas.
ANTORCHA_FRECUENCIA = 0.5

# --- Bloc de Notas ---
# LETRA_VIDA: Vida inicial; cantidad de daño necesario para derrotar al enemigo o jefe.
LETRA_VIDA = 1
# Tiempo entre saltos de las letras, en segundos.
LETRA_SALTITO_INTERVALO = 1.2
# Impulso horizontal y vertical de las letras, en píxeles por segundo; vertical negativo
# significa hacia arriba.
LETRA_SALTITO = (60, -220)  # px/s horizontal hacia Pix, vertical
# Velocidad de subida del borrado del Bloc, en píxeles por segundo.
PERSEGUIDOR_VELOCIDAD = 30  # el Cursor de texto sube borrando líneas
# Daño del borrado que persigue a Pix en el Bloc, en corazones.
PERSEGUIDOR_DANO = 2

# --- Sin Conexión ---
# Segundos antes de que desaparezca un cactus arrojado por el dinosaurio.
CACTUS_PERSISTENCIA = 2.5  # los que tira el dinosaurio desaparecen al rato
# PTERODACTILO_VELOCIDAD: Velocidad de movimiento, en píxeles por segundo.
PTERODACTILO_VELOCIDAD = 90
# Distancia horizontal de detección a la que se activa un pterodáctilo, en píxeles.
PTERODACTILO_ACTIVACION = 320  # px: empieza a volar cuando Pix está así de cerca
# Segundos antes de que desaparezca un pterodáctilo.
PTERODACTILO_PERSISTENCIA = 8.0
# Golpes necesarios para activar una antena.
ANTENA_GOLPES = 3
# ANTENA_TAMANO: Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra
# escala.
ANTENA_TAMANO = (12, 24)
# Vida del dinosaurio; cada antena activada elimina una unidad. Si se cambia, revisar las
# antenas del mapa.
DINOSAURIO_VIDA = 3  # una "vida" por antena
# Segundos de descanso entre ataques del dinosaurio en fase 1 y fase 2.
DINOSAURIO_REPOSO = (1.2, 0.7)  # pausa entre ataques en fase 1 / fase 2
# Segundos de aviso antes de la embestida del dinosaurio.
DINOSAURIO_AVISO = 0.8  # parpadeo antes de la embestida
# DINOSAURIO_EMBESTIDA_VELOCIDAD: Velocidad de movimiento, en píxeles por segundo.
DINOSAURIO_EMBESTIDA_VELOCIDAD = 220
# Duración de la embestida del dinosaurio, en segundos.
DINOSAURIO_EMBESTIDA_TIEMPO = 1.5
# DINOSAURIO_SALTO_VELOCIDAD: Impulso vertical del salto, en píxeles por segundo. Es negativo: -400
# sube más que -300.
DINOSAURIO_SALTO_VELOCIDAD = -320
# Distancia entre los cactus que deja caer el dinosaurio, en píxeles.
DINOSAURIO_CACTUS_DISPERSION = 48  # px entre los cactus que deja caer
# Duración del rugido del dinosaurio, en segundos.
DINOSAURIO_RUGIDO_TIEMPO = 0.6
# Velocidad de desplazamiento de los créditos, en píxeles del juego por segundo.
CREDITOS_VELOCIDAD = 12  # px/s

# --- Jefes ---
# Segundos que permanece el anuncio con el nombre del jefe.
JEFE_AVISO_TIEMPO = 2.5
# GUARDIAN_VIDA: Vida inicial; cantidad de daño necesario para derrotar al enemigo o jefe.
GUARDIAN_VIDA = 8
# Vida restante que activa la segunda fase del Guardián; mantenerla por debajo de GUARDIAN_VIDA.
GUARDIAN_FASE2_VIDA = 4
# GUARDIAN_VELOCIDAD: Velocidad de movimiento, en píxeles por segundo.
GUARDIAN_VELOCIDAD = 30
# Segundos de espera entre tajos del Guardián; la segunda fase los acelera.
GUARDIAN_TAJO_INTERVALO = 2.0
# Duración del aviso previo al tajo del Guardián, en segundos.
GUARDIAN_PREPARACION = 0.4  # parpadeo de aviso antes del tajo
# Duración de la ventana de daño del tajo del Guardián, en segundos.
GUARDIAN_TAJO_TIEMPO = 0.2
# Distancia máxima para que el Guardián inicie un tajo, en píxeles.
GUARDIAN_TAJO_RANGO = 3 * TAMANO_BALDOSA
# Ancho y alto de la colisión del tajo del Guardián, en píxeles.
GUARDIAN_TAJO_CAJA_COLISION = (20, 14)
# Duración de cada intervalo con o sin escudo, en segundos.
GUARDIAN_ESCUDO_TIEMPO = 2.0  # fase 2: escudo arriba / abajo, alternando
# Ancho y alto del área sólida del escudo del Guardián, en píxeles.
GUARDIAN_ESCUDO_TAMANO = (44, 44)
# GUARDIAN_SALTO_VELOCIDAD: Impulso vertical del salto, en píxeles por segundo. Es negativo:
# -400 sube más que -300.
GUARDIAN_SALTO_VELOCIDAD = -260
# Duración visual de la derrota del Guardián, en segundos; deja de bloquear al morir.
GUARDIAN_DERROTA_TIEMPO = .6  # Solo presentación; el jefe deja de bloquear la salida al morir.

# --- Barra de estabilidad ---
# ESTABILIDAD_MAXIMO: Capacidad máxima de la barra de estabilidad.
ESTABILIDAD_MAXIMO = 100
# ESTABILIDAD_REGENERACION: Puntos de estabilidad recuperados por segundo.
ESTABILIDAD_REGENERACION = 12
# ESTABILIDAD_REGENERACION_ESPERA: Segundos sin usar glitches antes de regenerar estabilidad.
ESTABILIDAD_REGENERACION_ESPERA = 1.0
# ESTABILIDAD_INESTABLE: Umbral de estabilidad por debajo del cual aparecen fallos.
ESTABILIDAD_INESTABLE = 25
# Segundos entre intentos de generar un fallo visual por baja estabilidad.
MICRO_ERROR_INTERVALO = 2.0
# Probabilidad de un fallo visual en cada intervalo; entre 0 y 1.
MICRO_ERROR_PROBABILIDAD = 0.20
# Duración de un fallo visual, en segundos.
MICRO_ERROR_TIEMPO = 0.5
# Segundos de aturdimiento al agotar la estabilidad.
ESTABILIDAD_ATURDIMIENTO_TIEMPO = 1.5
# Daño recibido al agotar la estabilidad.
ESTABILIDAD_ATURDIMIENTO_DANO = 1
# Número de fotogramas repetidos por cada fallo visual.
MICRO_ERROR_OMITIR_FOTOGRAMAS = 2

# --- Efectos (fx/) ---
# Intervalo de parpadeo de una pared glitcheada, en segundos.
FALLO_PARED_PARPADEO = 0.2
# Distancia máxima para recolocar a Pix fuera de un sólido al acabar Clip, en píxeles.
CLIP_EMPUJE_RADIO = 3 * TAMANO_BALDOSA  # distancia máxima para sacar a Pix de un sólido
# Separación de los canales de color al bajar la estabilidad, en píxeles.
RGB_SEPARACION_INESTABLE = 1  # px de separación de color con estabilidad baja
# Desplazamiento máximo de las bandas de Clip, en píxeles.
CLIP_LINEA_DESPLAZAMIENTO = 3  # px máximos que se desplazan las bandas durante Clip
# Fracción de píxeles afectados por ruido durante Clip; entre 0 y 1.
CLIP_RUIDO = 0.02  # fracción de píxeles con ruido durante Clip
# Sacudida al recibir daño: intensidad en píxeles y duración en segundos.
SACUDIDA_HERIDA = (3, 0.2)  # intensidad px, duración s
# Sacudida al agotarse la estabilidad: intensidad en píxeles y duración en segundos.
SACUDIDA_ATURDIMIENTO = (4, 0.4)
# Aceleración vertical de las partículas decorativas, en píxeles por segundo al cuadrado; no
# cambia la gravedad de Pix.
PARTICULA_GRAVEDAD = 300

# --- Glitches: coste, duración, tiempo de espera (s) ---
# Puntos de estabilidad gastados al activar esta habilidad.
CLIP_COSTE = 30
# Segundos durante los que Clip permite atravesar paredes glitcheadas.
CLIP_DURACION = 0.6
# Espera entre usos de Clip, en segundos.
CLIP_RECARGA = 1.0

# --- Sin Conexión ---
# Duración del recorrido automático de Chrome, en segundos.
SIN_CONEXION_AVANCE_AUTOMATICO_TIEMPO = 90
# Velocidad inicial y final del recorrido automático, en píxeles por segundo.
SIN_CONEXION_DESPLAZAMIENTO_VELOCIDAD = (100, 160)

# --- Cuarta pared y accesibilidad ---
# True permite el saludo por usuario y los efectos de ventana; valor inicial para nuevas partidas.
CUARTA_PARED = True  # saludar por el nombre de usuario y sacudir la ventana
# True permite capturar el escritorio como fondo; valor inicial, modificable en Opciones.
CAPTURAR_CUARTA_PARED = False  # captura del escritorio real; apagada por privacidad (se cambia desde Opciones)
# True reduce sacudidas y parpadeos; valor inicial para nuevas partidas.
REDUCIR_EFECTOS = False

# --- Crash y escritorio (Acto 2) ---
# Duración de la congelación inicial de la transición, en segundos.
RUPTURA_CONGELACION_TIEMPO = 2.0
# Duración de la rotura de la pantalla, en segundos.
RUPTURA_FRAGMENTACION_TIEMPO = 1.6
# Columnas y filas en que se divide la pantalla al romperse.
FRAGMENTACION_RUPTURA = (8, 5)  # columnas × filas de trozos de pantalla
# Altura lógica de la barra de tareas, en píxeles; debe coincidir con el suelo del escritorio.
BARRA_TAREAS_ALTO = 14  # 270 - 256: su borde superior coincide con la fila 16 de tiles
# Duración de un barrido de Defender en el escritorio, en segundos.
DEFENSOR_BARRIDO_TIEMPO = 3.0
# Cantidad de píxeles sueltos que acompañan a Pix desde el escritorio.
SUELTOS_PIXELES = 4  # píxeles sueltos alrededor de Pix desde el Acto 2

# --- Colores de interfaz y generación de imágenes ---
# Color RGB (rojo, verde, azul); cada componente va de 0 a 255.
COLOR_CIELO = (0x5F, 0xCD, 0xE4)
# Color RGB (rojo, verde, azul); cada componente va de 0 a 255.
# Color del generador de placeholders; editarlo no recolorea las imágenes PNG ya exportadas.
COLOR_HIERBA = (0x6A, 0xBE, 0x30)
# Color RGB (rojo, verde, azul); cada componente va de 0 a 255.
# Color del generador de placeholders; editarlo no recolorea las imágenes PNG ya exportadas.
COLOR_TIERRA = (0x8F, 0x56, 0x3B)
# Color RGB (rojo, verde, azul); cada componente va de 0 a 255.
COLOR_PIEDRA = (0x84, 0x7E, 0x87)
# Color RGB (rojo, verde, azul); cada componente va de 0 a 255.
# Color del generador de placeholders; editarlo no recolorea las imágenes PNG ya exportadas.
COLOR_PIX_ARMADURA = (0x30, 0x60, 0x82)
# Color RGB (rojo, verde, azul); cada componente va de 0 a 255.
COLOR_PIX_CAPA = (0xAC, 0x32, 0x32)
# Color RGB (rojo, verde, azul); cada componente va de 0 a 255.
COLOR_PIX_PENACHO = (0xFB, 0xF2, 0x36)
# Color RGB (rojo, verde, azul); cada componente va de 0 a 255.
COLOR_CONTORNO = (0x22, 0x20, 0x34)

# Color RGB (rojo, verde, azul); cada componente va de 0 a 255.
COLOR_FALLO_MAGENTA = (0xFF, 0x00, 0xFF)
# Color RGB (rojo, verde, azul); cada componente va de 0 a 255.
COLOR_FALLO_CIAN = (0x00, 0xFF, 0xFF)
# Color RGB (rojo, verde, azul); cada componente va de 0 a 255.
COLOR_FALLO_VERDE = (0x00, 0xFF, 0x41)
# Color RGB (rojo, verde, azul); cada componente va de 0 a 255.
# Color del generador de placeholders; editarlo no recolorea las imágenes PNG ya exportadas.
COLOR_MAZMORRA = (0xFF, 0x00, 0xDC)

# Color RGB (rojo, verde, azul); cada componente va de 0 a 255.
COLOR_WINDOWS_AZUL = (0x00, 0x78, 0xD4)
# Color RGB (rojo, verde, azul); cada componente va de 0 a 255.
COLOR_BARRA_TAREAS = (0x20, 0x20, 0x20)
# Color RGB del fondo de las ventanas (componentes entre 0 y 255).
COLOR_VENTANA = (0xFF, 0xFF, 0xFF)
# Color RGB (rojo, verde, azul); cada componente va de 0 a 255.
COLOR_VENTANA_BORDE = (0xCC, 0xCC, 0xCC)
# Color RGB (rojo, verde, azul); cada componente va de 0 a 255.
COLOR_TEXTO = (0x1A, 0x1A, 0x1A)

# Color RGB (rojo, verde, azul); cada componente va de 0 a 255.
COLOR_SIN_CONEXION_FONDO = (0xF7, 0xF7, 0xF7)
# Color RGB (rojo, verde, azul); cada componente va de 0 a 255.
COLOR_CASTILLO_FONDO = (0x3F, 0x3F, 0x74)

# Música y fondo por nivel (los niveles que no estén aquí usan el cielo y sin música)
# "next" es el destino del atajo F2; "act" >= 2 da a Pix los píxeles sueltos.
# NIVELES: Música, color, destino y acto por identificador de nivel. Conservar IDs para
# compatibilidad con las partidas.
NIVELES = {
    "spotify": {"music":None,"bg":(16,31,48),"next":"desktop","act":2},
    "recycle": {"music":"recycle.wav", "bg":(25,39,65), "next":"desktop", "act":2},
    "level1": {"music": "level1.wav", "bg": COLOR_CIELO, "next": "level2"},
    "level2": {"music": "level2.wav", "bg": COLOR_CASTILLO_FONDO, "next": "missing"},
    "missing": {"music": "level2.wav", "bg": (22, 21, 46), "next": "sandbox"},
    "sandbox": {"music": "level2.wav", "bg": (24, 30, 43), "next": "crash"},
    "explorer": {"music": "desktop.wav", "bg": (20, 28, 44), "next": "desktop", "act": 2},
    "whatsapp": {"music": "notepad.wav", "bg": (13, 35, 33), "next": "desktop", "act": 2},
    "youtube": {"music": "offline.wav", "bg": (25, 22, 30), "next": "desktop", "act": 3},
    "root": {"music": "recycle_boss.wav", "bg": (13, 17, 32), "next": "credits", "act": 3},
    "notepad": {"music": "notepad.wav", "bg": COLOR_VENTANA, "next": "desktop", "act": 2},
    "excel": {"music":"notepad.wav", "bg":(220,238,227), "next":"desktop", "act":2},
    "word": {"music": "notepad.wav", "bg": (222, 231, 242), "next": "desktop", "act": 2},
    "offline": {"music": "offline.wav", "bg": COLOR_SIN_CONEXION_FONDO, "next": "desktop", "act": 2},
}
# Color RGB (rojo, verde, azul); cada componente va de 0 a 255.
COLOR_DINOSAURIO = (0x53, 0x53, 0x53)

# --- Ajustes compartidos de audio, interfaz y campaña ---
# Velocidad mínima de caída, en píxeles por segundo, para reproducir el sonido de aterrizaje.
# ATERRIZAJE_MINIMO_VELOCIDAD: Velocidad mínima de caída, en píxeles por segundo, para reproducir el sonido
# de aterrizaje.
ATERRIZAJE_MINIMO_VELOCIDAD = 40
# Segundos que permanece un aviso breve del nivel.
NIVEL_AVISO_TIEMPO = 2.5
# Tamaño de la fuente de los avisos del nivel, en píxeles.
NIVEL_AVISO_FUENTE = 16
# Paleta RGB de las partículas de corrupción.
NIVEL_FALLO_COLORES = (COLOR_FALLO_MAGENTA, COLOR_FALLO_CIAN, COLOR_FALLO_VERDE)
# Paleta RGB de las partículas que deja un slime al morir.
NIVEL_BABA_COLORES = ((117, 166, 38), (179, 214, 64), (220, 234, 114))
# Cantidad de partículas emitidas al morir Pix.
NIVEL_MUERTE_PARTICULAS = 12
# Cantidad de partículas emitidas al usar Clip.
NIVEL_CLIP_PARTICULAS = 16
# Cantidad de partículas emitidas al derrotar un jefe.
NIVEL_JEFE_PARTICULAS = 48
# Margen adicional para hablar con un personaje o leer un cartel, en píxeles del juego.
NIVEL_CONVERSACION_ALCANCE = 6
# Intervalo de parpadeo del cursor de texto, en segundos.
NIVEL_CURSOR_TEXTO_PARPADEO = 0.4
# Opacidad de la zona borrada: 0 invisible, 255 opaca.
NIVEL_BORRADO_OPACIDAD = 60
# Paleta RGB del destello que acompaña los golpes.
NIVEL_GOLPE_COLORES = ((255, 241, 193), (255, 209, 105))
# Cantidad de partículas al acertar o fallar una letra.
NIVEL_LETRA_RESPUESTA_CANTIDAD = 6
# Velocidad de las partículas de letras, en píxeles por segundo.
NIVEL_LETRA_RESPUESTA_VELOCIDAD = 24
# Duración de las partículas de letras, en segundos.
NIVEL_LETRA_RESPUESTA_PERSISTENCIA = 0.25
# Paleta RGB del acierto de una letra.
NIVEL_LETRA_CORRECTA_COLORES = ((184, 221, 200), (255, 227, 160))
# Paleta RGB del error al elegir una letra.
NIVEL_LETRA_ERROR_COLORES = ((165, 61, 83), (232, 217, 222))
# Identificador de la música predeterminada del jefe; cada nivel puede elegir su propia pista.
NIVEL_JEFE_MUSICA = 'boss.ogg'
# Segundos de presentación de la derrota de un enemigo de la mazmorra.
# CAMPANA_ACTO1_DERROTA_TIEMPO: Segundos de presentación de la derrota de un enemigo de la mazmorra.
CAMPANA_ACTO1_DERROTA_TIEMPO = 0.8
# Margen de interacción con nodos de campaña, en píxeles del juego.
# CAMPANA_NODO_ALCANCE: Margen de interacción con nodos de campaña, en píxeles del juego.
CAMPANA_NODO_ALCANCE = 26
# Duración del eco que atrae al carcelero, en segundos.
# CAMPANA_ECO_TIEMPO: Duración del eco que atrae al carcelero, en segundos.
CAMPANA_ECO_TIEMPO = 4.0
# Tiempo necesario para leer un mensaje, en segundos.
# CAMPANA_LECTURA_TIEMPO: Tiempo necesario para leer un mensaje, en segundos.
CAMPANA_LECTURA_TIEMPO = 1.2
# Segundos de espera antes de poder omitir un anuncio en el recorrido de campaña.
CAMPANA_ANUNCIO_TIEMPO = 5.0
# Duración de un ciclo del pulso de los terminales, en segundos.
CAMPANA_PULSO_PERIODO = 3.0
# Límite temporal del tramo de actualización, en segundos.
CAMPANA_ACTUALIZACION_LIMITE = 120.0
# Tiempo de verificación de un mensaje, en segundos.
# CAMPANA_VERIFICACION_TIEMPO: Tiempo de verificación de un mensaje, en segundos.
CAMPANA_VERIFICACION_TIEMPO = 0.8
# Diálogos introductorios por ID de campaña; conservar las claves del diccionario.
CAMPANA_INTRODUCCION = {'missing': ['Pix: Hay una mazmorra bajo el castillo.', 'Las runas recuerdan tu posición. W crea un eco durante cuatro segundos. Cruza el sello mientras lo sostiene.'], 'sandbox': ['Pix: Aquí probaban las reglas del mundo.', 'Activa los terminales con W cuando el pulso esté verde. Las zonas rojas se anuncian antes de descargar.'], 'explorer': ['Cursor: Sigue las carpetas del proyecto. Necesito acceso a System32.', 'W abre una carpeta cercana. El nombre correcto está en la ruta superior; las otras son atajos falsos.'], 'whatsapp': ['Pix: ¿Por qué todos repiten el mismo mensaje?', 'Mantén W para leer y verificar el original. Evita los audios rojos; los avisos amarillos anticipan su llegada.'], 'youtube': ['Cursor: Una pestaña mantiene abierta la conexión.', 'Q/E cambia de pestaña. Cada consola indica cuál necesita. Los anuncios se pueden omitir después de cinco segundos.'], 'root': ['Cursor: Gracias por abrir todas las puertas. Ahora ocuparé tu lugar.', 'Pix: Nunca quisiste ayudarme.', 'Revoca sus tres permisos con W. Después esquiva el clic anunciado y golpea al Cursor cuando pierda el control.']}

# --- Interfaz, diálogos y mando (compartidos por todos los niveles) ---
# Zona muerta del stick, entre 0 y 1; mayor = requiere inclinarlo más para moverse.
ZONA_MUERTA_PALANCA = 0.5
# Oscurecimiento del fondo al pausar: 0 transparente, 255 negro.
PAUSA_ESCENA_OSCURECIMIENTO_OPACIDAD = 160
# Tamaño del texto del menú de pausa, en píxeles.
PAUSA_ESCENA_FUENTE_TAMANO = 16
# Tamaño del texto de Opciones, en píxeles.
OPCIONES_ESCENA_FUENTE_TAMANO = 16
# Cambio de volumen por pulsación, entre 0 y 1.
OPCIONES_ESCENA_VOLUMEN_PASO = 0.1
# Tamaño del texto de las opciones del menú principal, en píxeles.
TITULO_ESCENA_OPCION_TAMANO = 16
# Tamaño de la letra de los diálogos, en píxeles.
DIALOGO_ESCENA_FUENTE_TAMANO = 14
# Altura lógica de la caja de diálogo, en píxeles.
DIALOGO_ESCENA_CAJA_ALTO = 44
# Margen interior de los diálogos, en píxeles.
DIALOGO_ESCENA_MARGEN = 8
# Velocidad del efecto máquina de escribir, en caracteres por segundo.
DIALOGO_ESCENA_CARACTERES_POR_SEGUNDO = 60
# Número de líneas iniciales que se dibujan como título.
CREDITOS_ESCENA_TITULO_LINEAS = 2
# Separación entre líneas de créditos, en píxeles.
CREDITOS_ESCENA_LINEA_SEPARACION = 6
# Segundos que permanecen los créditos al terminar el desplazamiento.
CREDITOS_ESCENA_FIN_PAUSA = 2.0
# Límite superior del área visible de créditos, en píxeles del juego.
CREDITOS_ESCENA_VISTA_SUPERIOR = 60
# Límite inferior del área visible de créditos, en píxeles del juego.
CREDITOS_ESCENA_VISTA_INFERIOR = 230
# Posición vertical inicial de los créditos, en píxeles del juego.
CREDITOS_ESCENA_INICIO_Y = 72
# Duración del ciclo de demostración del personaje, en segundos.
PERSONAJE_ESCENA_VISTA_PREVIA_CICLO = 7.2
# Duración de la entrada del selector de personaje, en segundos.
PERSONAJE_ESCENA_ENTRADA_TIEMPO = 0.22
# Margen del indicador de vida, en píxeles del juego.
INTERFAZ_MARGEN = 4
# Separación entre corazones, en píxeles del juego.
INTERFAZ_CORAZON_SEPARACION = 2
# Tamaño del texto del HUD, en píxeles.
INTERFAZ_FUENTE_TAMANO = 12
# Ancho y alto de la barra de estabilidad, en píxeles del juego.
INTERFAZ_ESTABILIDAD_TAMANO = (60, 5)
# Tamaño de cada casilla de glitch del HUD, en píxeles del juego.
INTERFAZ_FALLO_RANURA = 14
# Separación vertical entre opciones de los menús, en píxeles del juego.
MENUS_ESPACIADO = 18
# Altura de cada brazo en primera persona, como fracción de la altura de la ventana.
PRIMERA_PERSONA_BRAZOS_BRAZO_ALTURAS = (0.73, 0.58)
# Posiciones normalizadas X/Y de anclaje de las manos; 0 es izquierda/arriba, 1 derecha/abajo.
PRIMERA_PERSONA_BRAZOS_BRAZO_ORIGENES = ((0.025, 0.97), (0.98, 0.98))
