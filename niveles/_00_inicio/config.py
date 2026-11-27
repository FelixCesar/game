"""AJUSTES DE INICIO

1. Cambia un número en AJUSTES RÁPIDOS.
2. Guarda el archivo y vuelve a abrir JUGAR.bat.
3. Los demás controles están abajo, en AJUSTES AVANZADOS.
"""
import settings as s

# s.ALGO significa «usar el valor general de settings.py». Para cambiar solo este nivel,
# sustituye s.ALGO por el valor que indica el comentario.

# ==================== AJUSTES RÁPIDOS ====================

# Segundos mínimos de la pantalla de carga. Por ejemplo, 2 para probar rápido o 10 para la
# presentación.
ARRANQUE_DURACION = 10.0

# ==================== AJUSTES AVANZADOS ====================

# --- Pantalla de carga ---
# Segundos de trabajo de carga por fotograma; menor = atiende los controles con más frecuencia.
CARGA_PRESUPUESTO = 0.006


# --- cinematicas/opening_scene.py ---
# Duración total de la cinemática, en segundos.
PROLOGO_ESCENA_DURACION = 18.0
# Instante del prólogo en que la habitación queda vacía, en segundos.
PROLOGO_ESCENA_VACIA_HABITACION = 11.3
# Instantes absolutos en segundos y sonidos sincronizados con la cinemática.
PROLOGO_ESCENA_SENALES = ((6.5, 'intro_click.wav'), (8.0, 'intro_grab.wav'), (8.9, 'intro_scrape.wav'), (8.9, 'intro_pull.wav'), (12.8, 'intro_fall.wav'), (14.5, 'intro_wake.wav'))
