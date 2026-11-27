# NULL

Aventura de plataformas y puzzles en pixel art: recorre un mundo que se corrompe y escapa hacia las aplicaciones del escritorio.

## Requisitos

- Windows 10 u 11 de 64 bits.
- Git para clonar el repositorio.
- Python 3.14 de 64 bits. Durante la instalación, marca **Add python.exe to PATH**. El proyecto se ha probado con Python 3.14.8.

El repositorio contiene el código y los recursos. El entorno de Python y el ejecutable compilado no se incluyen.

## 1. Clonar el repositorio

Abre PowerShell o la terminal de Visual Studio Code y ejecuta:

```powershell
git clone --branch master https://github.com/FelixCesar/game.git
cd game
```

## 2. Preparar el juego

Ejecuta estos comandos dentro de la carpeta `game`. El primero debe mostrar Python 3.14.x:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Este paso necesita internet para descargar las dependencias y se realiza una sola vez por PC. No necesitas activar el entorno virtual.

## 3. Jugar

Haz doble clic en **JUGAR.bat** o ejecuta desde la terminal:

```powershell
.\.venv\Scripts\python.exe main.py
```

Al abrir el juego, espera la presentación y selecciona **Nueva partida** o **Continuar**. Las partidas se guardan en `%APPDATA%\NULL`.

En Visual Studio Code, abre la carpeta completa `game`; abre **Terminal → Nueva terminal** y utiliza el mismo comando.

## Controles

| Acción | Teclas |
| --- | --- |
| Moverse | A / D o flechas |
| Saltar | Espacio / Z |
| Atacar | X / J |
| Impulso rápido | Shift / K |
| Usar Clip | C / L |
| Interactuar | W / flecha arriba |
| Confirmar | Enter |
| Pausar | Esc / P |

## Organización y ajustes

- `settings.py`: ajustes generales en español, como velocidad, salto, vida y volumen.
- `niveles/`: carpetas numeradas desde `_00_inicio` hasta `_16_regreso`. Cada una contiene su configuración, código y recursos propios.
- `general/`: código y recursos compartidos, incluidos Pix y Cursor.

Para cambiar un ajuste, modifica `settings.py` o el `config.py` del nivel, guarda el archivo y reinicia el juego. Cambiar el código no actualiza un EXE ya compilado.

## Si no abre

- **No reconoce `git`:** instala Git y vuelve a abrir la terminal.
- **No reconoce `python` o abre Microsoft Store:** instala Python 3.14, activa **Add python.exe to PATH** y vuelve a abrir la terminal.
- **No existe `.venv\Scripts\python.exe`:** completa el paso 2 dentro de la carpeta `game`.
- **Falta `pygame`, `pytmx`, `numpy` o `PIL`:** vuelve a ejecutar la instalación de `requirements.txt` con el Python de `.venv`.
- **La ventana se cierra o aparece un error:** abre el juego desde la terminal para poder leer el mensaje completo.

Conserva juntas las carpetas `general` y `niveles`, `settings.py` y `main.py`; el juego necesita sus recursos para funcionar.
