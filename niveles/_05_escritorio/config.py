"""AJUSTES DE ESCRITORIO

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

# Límite de velocidad del acompañante, en píxeles del juego por segundo.
CURSOR_SEGUIMIENTO_VELOCIDAD = 360

# Rapidez de respuesta del seguimiento (1/s); mayor = se acerca antes a su objetivo.
CURSOR_SEGUIMIENTO_RESPUESTA = 8.0

# Amplitud de su flotación decorativa, en píxeles; 0 elimina la oscilación.
CURSOR_OSCILACION_AMPLITUD = 1.25

# Duración de un barrido de Defender en el escritorio, en segundos. Valor de referencia: 3.0.
DEFENSOR_BARRIDO_TIEMPO = s.DEFENSOR_BARRIDO_TIEMPO

# ==================== AJUSTES AVANZADOS ====================


# --- Predeterminados heredados de settings.py ---
# Duración de la congelación inicial de la transición, en segundos.
RUPTURA_CONGELACION_TIEMPO = s.RUPTURA_CONGELACION_TIEMPO
# Columnas y filas en que se divide la pantalla al romperse.
FRAGMENTACION_RUPTURA = s.FRAGMENTACION_RUPTURA
# Duración de la rotura de la pantalla, en segundos.
RUPTURA_FRAGMENTACION_TIEMPO = s.RUPTURA_FRAGMENTACION_TIEMPO
# Altura lógica de la barra de tareas, en píxeles; debe coincidir con el suelo del escritorio.
BARRA_TAREAS_ALTO = s.BARRA_TAREAS_ALTO

# --- cinematicas/crash_scene.py ---
# Aterrizaje tiempo; valor en segundos.
RUPTURA_ESCENA_ATERRIZAJE_TIEMPO = 0.55
# Ventana tiempo; valor en segundos.
RUPTURA_ESCENA_VENTANA_TIEMPO = 4.2
# Recepción tiempo; valor en segundos.
RUPTURA_ESCENA_RECEPCION_TIEMPO = 4.5
# Ancho y alto de la colisión, en píxeles del juego; el dibujo puede tener otra escala.
RUPTURA_ESCENA_FUENTE_TAMANO = 12
# Instante de la transición en el que empieza la corrupción intensa, en segundos.
RUPTURA_ESCENA_EFECTOS_INICIO = 3.3

# --- escena.py ---
# Fila de tiles que actúa como suelo del escritorio; revisar iconos si se cambia.
ESCENA_SUELO_FILA = 16
# Tamaño de la letra de las etiquetas de iconos, en píxeles.
ESCENA_ETIQUETA_FUENTE = 10
# Tamaño de la letra de los avisos del escritorio, en píxeles.
ESCENA_AVISO_FUENTE = 12
# Iconos: ID, etiqueta, columna, fila y destino. Los IDs enlazan el progreso; las posiciones
# están en tiles.
ESCENA_ICONOS = (('notepad', 'Bloc de notas', 3, 14, 'notepad'), ('recycle_bin', 'Papelera', 7, 12, 'recycle'), ('word', 'Word', 11, 10, 'word'), ('excel', 'Excel', 15, 8, 'excel'), ('spotify', 'Spotify', 19, 10, 'spotify'), ('whatsapp', 'WhatsApp', 23, 12, 'whatsapp'), ('explorer', 'Explorador', 7, 8, 'explorer'), ('youtube', 'YouTube', 22, 8, 'youtube'), ('root', 'C: / Sistema', 25, 6, 'root'), ('chrome', 'Google Chrome', 26, 14, 'offline'), ('firefox', 'Firefox', 27, 10, None))

# --- Pix en este nivel (se multiplican por los ajustes generales) ---

# --- Seguimiento del acompañante Cursor ---
# Velocidad angular de la flotación, en radianes por segundo.
CURSOR_OSCILACION_FRECUENCIA = 3.0
