"""Constantes globales de NULL. Valores en píxeles de la resolución interna y en segundos."""

from pathlib import Path

# --- General ---
DEBUG = True
TITLE = "NULL"
BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"

# --- Pantalla ---
INTERNAL_WIDTH = 480
INTERNAL_HEIGHT = 270
DEFAULT_SCALE = 3
FULLSCREEN = False
FPS = 60
MAX_DT = 1 / 30

# --- Mundo ---
TILE_SIZE = 16
MAPS_DIR = ASSETS_DIR / "maps"
LEVEL_ORDER = ("level1", "level2")
CAMERA_SMOOTHING = 8  # 1/s: cuánto se acerca la cámara a Pix por segundo
ANIM_FPS = 10

# --- Física de Pix ---
PLAYER_HITBOX = (10, 14)
RUN_SPEED = 110
ACCEL_GROUND = 900
DECEL_GROUND = 1100
ACCEL_AIR = 600
GRAVITY = 900
MAX_FALL_SPEED = 300
JUMP_VELOCITY = -300
JUMP_CUT_MULTIPLIER = 0.45
COYOTE_TIME = 0.08
JUMP_BUFFER = 0.10
DASH_SPEED = 260
DASH_TIME = 0.15
DASH_COOLDOWN = 0.6
AIR_DASHES = 1
DROP_THROUGH_TIME = 0.2  # ↓ + salto: tiempo ignorando plataformas de un sentido

# --- Combate ---
MAX_HEARTS = 5
SWORD_DAMAGE = 1
SWORD_HITBOX = (14, 10)
SWORD_ACTIVE_TIME = 0.12
ATTACK_COOLDOWN = 0.30
COMBO_MAX = 3
COMBO_WINDOW = 0.25
KNOCKBACK = (120, -150)
INVINCIBILITY_TIME = 1.0
FALL_DAMAGE = 1
HAZARD_DAMAGE = 1
HURT_TIME = 0.25  # sin control tras el golpe
BLINK_INTERVAL = 0.1
DEATH_DELAY = 1.0  # animación de muerte antes de la ventana de error

# --- Enemigos (PERSONAJES.md; las velocidades no estaban definidas) ---
ENEMY_DAMAGE = 1
ENEMY_FLASH_TIME = 0.1
DEFAULT_PATROL = 3 * TILE_SIZE  # a cada lado si el mapa no da patrol_min/max
SLIME_HP, SLIME_SPEED = 1, 30
BAT_HP, BAT_AMPLITUDE, BAT_FREQUENCY = 1, 8, 2.0
BAT_SIGHT, BAT_SWOOP_SPEED = 80, 70
GUARD_HP, GUARD_SPEED = 2, 35
GUARD_SIGHT, GUARD_CHARGE_SPEED = 5 * TILE_SIZE, 140
GUARD_CHARGE_TIME, GUARD_REST_TIME = 0.8, 1.0

# --- Pickups ---
PICKUP_BOB_AMPLITUDE, PICKUP_BOB_SPEED = 2, 4.0
FRAGMENTS_PER_LEVEL = 3
TORCH_AMPLITUDE, TORCH_FREQUENCY = 24, 0.5  # px, ciclos por segundo

# --- Bloc de Notas ---
LETTER_HP = 1
LETTER_HOP_INTERVAL = 1.2
LETTER_HOP = (60, -220)  # px/s horizontal hacia Pix, vertical
CHASER_SPEED = 30  # el Cursor de texto sube borrando líneas
CHASER_DAMAGE = 2

# --- Sin Conexión ---
CACTUS_LIFETIME = 2.5  # los que tira el dinosaurio desaparecen al rato
PTERO_SPEED = 90
PTERO_WAKE = 320  # px: empieza a volar cuando Pix está así de cerca
PTERO_LIFETIME = 8.0
ANTENNA_HITS = 3
ANTENNA_SIZE = (12, 24)
DINO_HP = 3  # una "vida" por antena
DINO_IDLE = (1.2, 0.7)  # pausa entre ataques en fase 1 / fase 2
DINO_WARN = 0.8  # parpadeo antes de la embestida
DINO_CHARGE_SPEED = 220
DINO_CHARGE_TIME = 1.5
DINO_JUMP_VELOCITY = -320
DINO_CACTUS_SPREAD = 48  # px entre los cactus que deja caer
DINO_ROAR_TIME = 0.6
CREDITS_SPEED = 24  # px/s

# --- Jefes ---
BOSS_BANNER_TIME = 2.5
GUARDIAN_HP = 8
GUARDIAN_PHASE2_HP = 4
GUARDIAN_SPEED = 30
GUARDIAN_SLASH_INTERVAL = 2.0
GUARDIAN_WINDUP = 0.4  # parpadeo de aviso antes del tajo
GUARDIAN_SLASH_TIME = 0.2
GUARDIAN_SLASH_RANGE = 3 * TILE_SIZE
GUARDIAN_SLASH_HITBOX = (20, 14)
GUARDIAN_SHIELD_TIME = 2.0  # fase 2: escudo arriba / abajo, alternando
GUARDIAN_SHIELD_SIZE = (44, 44)
GUARDIAN_JUMP_VELOCITY = -260

# --- Barra de estabilidad ---
STABILITY_MAX = 100
STABILITY_REGEN = 12
STABILITY_REGEN_DELAY = 1.0
STABILITY_UNSTABLE = 25
MICRO_ERROR_INTERVAL = 2.0
MICRO_ERROR_CHANCE = 0.20
MICRO_ERROR_TIME = 0.5
STABILITY_STUN_TIME = 1.5
STABILITY_STUN_DAMAGE = 1
MICRO_ERROR_SKIP_FRAMES = 2

# --- Efectos (fx/) ---
GLITCH_WALL_BLINK = 0.2
CLIP_PUSH_RADIUS = 3 * TILE_SIZE  # distancia máxima para sacar a Pix de un sólido
RGB_SPLIT_UNSTABLE = 1  # px de separación de color con estabilidad baja
CLIP_LINE_SHIFT = 3  # px máximos que se desplazan las bandas durante Clip
CLIP_NOISE = 0.02  # fracción de píxeles con ruido durante Clip
SHAKE_HURT = (3, 0.2)  # intensidad px, duración s
SHAKE_STUN = (4, 0.4)
PARTICLE_GRAVITY = 300

# --- Glitches: coste, duración, cooldown (s) ---
CLIP_COST, CLIP_DURATION, CLIP_COOLDOWN = 30, 0.6, 1.0
LAG_CLONE_COST, LAG_CLONE_DURATION, LAG_CLONE_COOLDOWN = 25, 4.0, 1.5
GRAVITY_FLIP_COST, GRAVITY_FLIP_DURATION, GRAVITY_FLIP_COOLDOWN = 35, 3.0, 2.0
COPY_PASTE_COST, COPY_PASTE_COOLDOWN = 20, 1.0  # 20 al copiar + 20 al pegar
REWIND_COST, REWIND_SECONDS, REWIND_COOLDOWN = 40, 3.0, 6.0
REWIND_BUFFER_FRAMES = 180
ALT_TAB_COST, ALT_TAB_COOLDOWN = 30, 2.0
NOCLIP_COST, NOCLIP_DURATION, NOCLIP_COOLDOWN, NOCLIP_SPEED = 60, 2.0, 10.0, 140

# --- Sin Conexión ---
OFFLINE_AUTOSCROLL_TIME = 60
OFFLINE_SCROLL_SPEED = (100, 160)

# --- Cuarta pared y accesibilidad ---
# Valores por defecto de las opciones (el jugador los cambia en Opciones y van a save.json)
FOURTH_WALL = True  # saludar por el nombre de usuario y sacudir la ventana
FOURTH_WALL_CAPTURE = False  # captura del escritorio real; apagada por privacidad (DECISIONES.md)
REDUCE_EFFECTS = False

# --- Crash y escritorio (Acto 2) ---
CRASH_FREEZE_TIME = 2.0
CRASH_SHATTER_TIME = 1.6
CRASH_HELLO_TIME = 2.5
CRASH_GLITCH_MAX = 4  # px de separación RGB al final del congelado
CRASH_PIECES = (8, 5)  # columnas × filas de trozos de pantalla
WINDOW_SHAKE = (8, 0.8)  # px, s (o sacudida de cámara si no se puede mover la ventana)
TASKBAR_HEIGHT = 14  # 270 - 256: su borde superior coincide con la fila 16 de tiles
DEFENDER_SWEEP_TIME = 3.0
LOOSE_PIXELS = 4  # píxeles sueltos alrededor de Pix desde el Acto 2
CURSOR_BOB = 3

# --- Paletas (ARTE_Y_AUDIO.md) ---
COLOR_SKY = (0x5F, 0xCD, 0xE4)
COLOR_GRASS = (0x6A, 0xBE, 0x30)
COLOR_DIRT = (0x8F, 0x56, 0x3B)
COLOR_STONE = (0x84, 0x7E, 0x87)
COLOR_PIX_ARMOR = (0x30, 0x60, 0x82)
COLOR_PIX_CAPE = (0xAC, 0x32, 0x32)
COLOR_PIX_PLUME = (0xFB, 0xF2, 0x36)
COLOR_OUTLINE = (0x22, 0x20, 0x34)

COLOR_GLITCH_MAGENTA = (0xFF, 0x00, 0xFF)
COLOR_GLITCH_CYAN = (0x00, 0xFF, 0xFF)
COLOR_GLITCH_GREEN = (0x00, 0xFF, 0x41)
COLOR_MISSING = (0xFF, 0x00, 0xDC)

COLOR_WIN_BLUE = (0x00, 0x78, 0xD4)
COLOR_TASKBAR = (0x20, 0x20, 0x20)
COLOR_WINDOW = (0xFF, 0xFF, 0xFF)
COLOR_WINDOW_BORDER = (0xCC, 0xCC, 0xCC)
COLOR_TEXT = (0x1A, 0x1A, 0x1A)

COLOR_OFFLINE_BG = (0xF7, 0xF7, 0xF7)
COLOR_CASTLE_BG = (0x3F, 0x3F, 0x74)

# Música y fondo por nivel (los niveles que no estén aquí usan el cielo y sin música)
# "next" es el destino del atajo F2; "act" >= 2 da a Pix los píxeles sueltos.
LEVELS = {
    "level1": {"music": "level1.ogg", "bg": COLOR_SKY, "next": "level2"},
    "level2": {"music": "level2.ogg", "bg": COLOR_CASTLE_BG, "next": "crash"},
    "notepad": {"music": "notepad.ogg", "bg": COLOR_WINDOW, "next": "desktop", "act": 2},
    "offline": {"music": "offline.ogg", "bg": COLOR_OFFLINE_BG, "next": "credits", "act": 2},
}
COLOR_DINO = (0x53, 0x53, 0x53)
