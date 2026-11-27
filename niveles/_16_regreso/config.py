"""AJUSTES DE REGRESO

1. Cambia un número en AJUSTES RÁPIDOS.
2. Guarda el archivo y vuelve a abrir JUGAR.bat.
3. Los demás controles están abajo, en AJUSTES AVANZADOS.
"""
import settings as s

# s.ALGO significa «usar el valor general de settings.py». Para cambiar solo este nivel,
# sustituye s.ALGO por el valor que indica el comentario.

# ==================== AJUSTES RÁPIDOS ====================

# Duración total de la cinemática de entrada, en segundos.
REGRESO_CASA_ESCENA_ENTRADA_DURACION = 21.0

# ==================== AJUSTES AVANZADOS ====================


# --- cinematicas/homecoming_scene.py ---
# Instantes absolutos y sonidos de la entrada, en segundos.
REGRESO_CASA_ESCENA_ENTRADA_SENALES = ((0.2, 'shatter.wav'), (2.4, 'intro_click.wav'), (3.2, 'checkpoint.wav'), (6.0, 'intro_scrape.wav'), (8.5, 'intro_pull.wav'), (11.5, 'land.wav'), (14.0, 'intro_wake.wav'), (17.0, 'intro_click.wav'))
