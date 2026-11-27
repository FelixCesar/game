"""Configuraciones de los niveles, ajustes de Pix y errores legibles antes de abrir la ventana."""
from importlib import import_module
from math import isfinite

import settings as s

LEVEL_CONFIGS = {
    'level1': '_01_pradera',
    'level2': '_02_castillo',
    'missing': '_03_mazmorra',
    'sandbox': '_04_bastidores',
    'desktop': '_05_escritorio',
    'notepad': '_06_bloc',
    'offline': '_07_chrome',
    'word': '_08_word',
    'excel': '_09_excel',
    'recycle': '_10_papelera',
    'spotify': '_11_spotify',
    'explorer': '_12_explorador',
    'whatsapp': '_13_whatsapp',
    'youtube': '_14_youtube',
    'root': '_15_umbral',
    'menu': '_00_inicio',
    'home': '_16_regreso',
}
PLAYER_FIELDS = {
    'speed_multiplier': 'MULTIPLICADOR_VELOCIDAD_JUGADOR',
    'jump_multiplier': 'MULTIPLICADOR_SALTO_JUGADOR',
    'gravity_multiplier': 'MULTIPLICADOR_GRAVEDAD_JUGADOR',
    'dash_multiplier': 'MULTIPLICADOR_IMPULSO_JUGADOR',
}


def level_config(level_id: str):
    owner = LEVEL_CONFIGS.get(level_id)
    return import_module(f'niveles.{owner}.config') if owner else None


def apply_player_tuning(player, level_id: str) -> None:
    """Los multiplicadores locales se aplican al crear o reiniciar al protagonista."""
    config = level_config(level_id)
    for attribute, setting in PLAYER_FIELDS.items():
        setattr(player, attribute, getattr(config, setting, 1.0))


def _finite(value) -> bool:
    if isinstance(value, float):
        return isfinite(value)
    if isinstance(value, (tuple, list)):
        return all(_finite(item) for item in value)
    if isinstance(value, dict):
        return all(_finite(item) for item in value.values())
    return True


def _setting_error(name: str, value) -> str | None:
    if not _finite(value):
        return 'no admite infinito ni NaN'
    number = isinstance(value, (int, float)) and not isinstance(value, bool)
    if name in ('DEPURACION', 'PANTALLA_COMPLETA', 'REDUCIR_EFECTOS', 'CUARTA_PARED', 'CAPTURAR_CUARTA_PARED') or name.endswith('_INVULNERABLE'):
        return None if isinstance(value, bool) else 'debe ser True o False'
    if name.endswith('_OPACIDAD'):
        return None if number and 0 <= value <= 255 else 'debe estar entre 0 y 255'
    if name in ('VOLUMEN_MUSICA', 'VOLUMEN_EFECTOS', 'OPCIONES_ESCENA_VOLUMEN_PASO', 'ZONA_MUERTA_PALANCA') or name.endswith('_FRACCION'):
        return None if number and 0 <= value <= 1 else 'debe ser un número entre 0 y 1'
    if name in ('FOTOGRAMAS_SEGUNDO', 'ESCALA_INICIAL', 'ANCHO_INTERNO', 'ALTO_INTERNO', 'COMBO_MAXIMO'):
        return None if isinstance(value, int) and not isinstance(value, bool) and value > 0 else 'debe ser un entero positivo'
    if name in ('SUELTOS_PIXELES', 'FRAGMENTOS_POR_NIVEL', 'MICRO_ERROR_OMITIR_FOTOGRAMAS') or name.endswith(('_PARTICULAS', '_CANTIDAD')):
        return None if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else 'debe ser un entero no negativo'
    if name.startswith('COLOR_'):
        return None if isinstance(value, (tuple, list)) and len(value) == 3 and all(isinstance(n, int) and not isinstance(n, bool) and 0 <= n <= 255 for n in value) else 'requiere tres enteros RGB entre 0 y 255'
    if name.endswith('_VIDA') or name in ('VIDA_MAXIMA', 'TAMANO_BALDOSA', 'IMPULSOS_AEREOS', 'ANTENA_GOLPES') or name.startswith('DANO_') or name.endswith('_DANO'):
        minimum = 0 if name.startswith('DANO_') or name.endswith(('_DANO', '_FASE2_VIDA')) or name == 'IMPULSOS_AEREOS' else 1
        return None if isinstance(value, int) and not isinstance(value, bool) and value >= minimum else f'debe ser un entero mayor o igual a {minimum}'
    if name == 'FUERZA_SALTO' or name.endswith(('_SALTO_VELOCIDAD', '_REBOTE_VELOCIDAD')):
        return None if number and value <= 0 else 'debe ser cero o negativo (arriba es Y negativo)'
    if name == 'FRAGMENTACION_RUPTURA':
        return None if isinstance(value, (tuple, list)) and len(value) == 2 and all(isinstance(n, int) and not isinstance(n, bool) and n > 0 for n in value) else 'requiere dos enteros positivos (columnas, filas)'
    if name.startswith('TAMANO_') or name.endswith('_TAMANO') or name == 'CAJA_COLISION_JUGADOR':
        dimensions = value if isinstance(value, (tuple, list)) else (value,)
        return None if dimensions and all(isinstance(n, (int, float)) and not isinstance(n, bool) and n > 0 for n in dimensions) else 'sus dimensiones deben ser positivas'
    if name in ('FOTOGRAMAS_ANIMACION', 'FOTOGRAMAS_SEGUNDO', 'PASO_TIEMPO_MAXIMO', 'ESCALA_INICIAL', 'ANCHO_INTERNO', 'ALTO_INTERNO', 'DEFENSOR_BARRIDO_TIEMPO', 'SIN_CONEXION_AVANCE_AUTOMATICO_TIEMPO', 'RUPTURA_ESCENA_ATERRIZAJE_TIEMPO') or name.endswith(('_FOTOGRAMAS_SEGUNDO', '_DURACION', '_PERIODO', '_PULSO')):
        return None if number and value > 0 else 'debe ser un número mayor que cero'
    if (name.startswith('VELOCIDAD_') or name.endswith('_VELOCIDAD')) and isinstance(value, (tuple, list)):
        return None if all(isinstance(n, (int, float)) and not isinstance(n, bool) and n >= 0 for n in value) else 'sus velocidades deben ser números no negativos'
    if name.startswith('MULTIPLICADOR_') or name in ('GRAVEDAD', 'TOLERANCIA_SALTO_BORDE', 'VELOCIDAD_CAMINAR', 'VELOCIDAD_IMPULSO', 'VELOCIDAD_CAIDA_MAXIMA', 'DURACION_IMPULSO', 'RECARGA_IMPULSO', 'RECARGA_ATAQUE', 'ACELERACION_SUELO', 'ACELERACION_AIRE', 'DESACELERACION_SUELO') or name.endswith(('_MULTIPLICADOR', '_VELOCIDAD', '_RECARGA', '_INTERVALO', '_TIEMPO', '_ESPERA', '_COSTE', '_RESPUESTA', '_VIDA', '_TIEMPO_VIDA', '_PERSISTENCIA')):
        return None if number and value >= 0 else 'debe ser un número no negativo'
    if name.endswith(('_REPOSO', '_DESCANSO', '_RECUPERACION', '_ADVERTENCIA', '_LANZAMIENTO', '_TAMBALEO', '_REVISION')):
        times = value if isinstance(value, (tuple, list)) else (value,)
        return None if all(isinstance(n, (int, float)) and not isinstance(n, bool) and n >= 0 for n in times) else 'sus tiempos deben ser números no negativos'
    return None


def _cue_errors(filename: str, module) -> list[str]:
    errors = []
    for name, cues in vars(module).items():
        if not name.endswith('_SENALES'):
            continue
        prefix = name.removesuffix('_SENALES')
        duration = getattr(module, prefix + '_DURACION', None)
        durations = getattr(module, prefix + '_DURACIONES', None)
        if isinstance(durations, dict):
            if not durations or any(not isinstance(n, (int, float)) or isinstance(n, bool) or not isfinite(n) or n <= 0 for n in durations.values()):
                errors.append(f'{filename}: {prefix}_DURACIONES necesita duraciones positivas y finitas')
            else:
                duration = min(durations.values())
        tracks = cues.items() if isinstance(cues, dict) else ((None, cues),)
        for mode, track in tracks:
            previous = -1
            end = durations.get(mode, duration) if isinstance(durations, dict) else duration
            if not isinstance(track, (list, tuple)):
                errors.append(f'{filename}: {name} debe ser una secuencia de (segundo, sonido)')
                continue
            for cue in track:
                if (not isinstance(cue, (list, tuple)) or len(cue) != 2
                        or not isinstance(cue[0], (int, float)) or isinstance(cue[0], bool)
                        or not isfinite(cue[0]) or cue[0] < previous or cue[0] < 0
                        or not isinstance(cue[1], str)):
                    errors.append(f'{filename}: {name} contiene una señal inválida o fuera de orden')
                    break
                previous = cue[0]
                if isinstance(end, (int, float)) and not isinstance(end, bool) and cue[0] > end:
                    errors.append(f'{filename}: {name} tiene una señal en {cue[0]} s posterior al final ({end} s)')
                    break
    return errors


def validate_settings() -> list[str]:
    """Devuelve archivo, variable y causa; no modifica ni corrige valores silenciosamente."""
    configs = [('settings.py', s)]
    configs += [(f'niveles/{owner}/config.py', level_config(level_id))
                for level_id, owner in LEVEL_CONFIGS.items()]
    errors = []
    for filename, module in configs:
        for name, value in vars(module).items():
            if not name.isupper() or name.startswith('_'):
                continue
            error = _setting_error(name, value)
            if error:
                errors.append(f'{filename}: {name} {error}; valor actual: {value!r}')
        hp = getattr(module, 'GUARDIAN_VIDA', None)
        phase_hp = getattr(module, 'GUARDIAN_FASE2_VIDA', None)
        if isinstance(hp, (int, float)) and isinstance(phase_hp, (int, float)) and phase_hp > hp:
            errors.append(f'{filename}: GUARDIAN_FASE2_VIDA no puede superar GUARDIAN_VIDA')
        errors.extend(_cue_errors(filename, module))
    return errors


def require_valid_settings() -> None:
    errors = validate_settings()
    if errors:
        raise ValueError('Revisa estos ajustes antes de iniciar NULL:\n' + '\n'.join(errors))
