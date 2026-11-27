"""Carga por tareas reales, atendiendo eventos entre bloques de preparación."""

import logging
import time
from xml.etree.ElementTree import ParseError

import pygame

import settings as s
from niveles._00_inicio import config as cfg
from general.core import save
from general.entities.player import PlayerState
from general.scenes.base_scene import Scene
from niveles._05_escritorio.escena import DesktopScene
from general.scenes.levels import open_level
from general.meta.windows_icons import installed_icons
from general.ui.loading_art import LoadingArt


log = logging.getLogger(__name__)
CARGA_PRESUPUESTO = cfg.CARGA_PRESUPUESTO


class LoadingScene(Scene):
    ARRANQUE_DURACION = cfg.ARRANQUE_DURACION

    def __init__(self, game, level_id: str, candidate: dict | None = None) -> None:
        super().__init__(game)
        self.level_id = level_id
        self.candidate = candidate
        self.ready: Scene | None = None
        self.shown = False
        self.completed = 0
        self.error = ""
        self.status = "Preparando tu aventura"
        self.art = LoadingArt(game.assets)
        self.boot_background = None
        self.time = 0.0
        self.elapsed = 0.0
        self.complete_shown = False
        if level_id == "menu":
            self.status = "Iniciando NULL"
            self.jobs = [
                ("Preparando el paisaje", self._load_boot_background),
                ("Afinando la señal", lambda: game.audio.play_music("title.wav")),
                ("Preparando la navegación", lambda: game.assets.sound("sounds/ui_move.wav")),
                ("Preparando la entrada", lambda: game.assets.sound("sounds/ui_confirm.wav")),
                ("Preparando el regreso", lambda: game.assets.sound("sounds/ui_back.wav")),
                ("Recuperando Crown Quest", lambda: game.assets.image("art/pradera/fondo_v1.png")),
                ("Preparando los textos", lambda: game.assets.font(None, 64)),
                ("Preparando las opciones", lambda: game.assets.font(None, 16)),
                ("Construyendo el menu", self._build),
                ("Preparando la imagen", self._prepare_presentation),
            ]
            return
        paths = [f"sprites/pix_{state.value}.png" for state in PlayerState]
        paths += [f"sprites/{name}.png" for name in ("heart", "fragment", "checkpoint")]
        names = {
            "level1": ("npc_lorem", "sign", "slime", "bat"),
            "level2": ("sign", "missing_guard", "torch", "test_guardian"),
            "notepad": ("letter",),
            "offline": ("cactus", "pterodactyl", "dino"),
            "word": ("sign",),
            "excel": ("sign",),
            "desktop": (),
        }
        paths += [f"sprites/{name}.png" for name in names.get(level_id, ())]
        if level_id == 'root':
            from niveles._15_umbral.arte.threshold_art import ThresholdArt
            from niveles._15_umbral.cinematicas.threshold_betrayal_scene import ThresholdBetrayalScene
            from niveles._16_regreso.cinematicas.homecoming_scene import HomecomingScene
            paths.extend(dict.fromkeys((*ThresholdArt.SOURCES,*ThresholdBetrayalScene.SOURCES,*HomecomingScene.SOURCES)))
        if level_id == 'youtube':
            from niveles._14_youtube.arte.video_art import VideoArt
            from niveles._14_youtube.cinematicas.video_cinematic_scene import VideoCinematicScene
            paths.extend(VideoArt.SOURCES)
            paths.extend(path for path in VideoCinematicScene.SOURCES if path not in paths)
        if level_id == 'whatsapp':
            from niveles._13_whatsapp.arte.chat_art import ChatArt
            from niveles._13_whatsapp.cinematicas.chat_cinematic_scene import ChatCinematicScene
            paths.extend(ChatArt.SOURCES)
            paths.extend(path for path in ChatCinematicScene.SOURCES if path not in paths)
        if level_id == 'explorer':
            from niveles._12_explorador.cinematicas.explorer_cinematic_scene import ExplorerCinematicScene
            from niveles._12_explorador.arte.explorer_art import ExplorerArt
            paths.extend(dict.fromkeys((*ExplorerArt.SOURCES,*ExplorerCinematicScene.SOURCES)))
        if level_id in ('spotify','recycle','desktop','level1','level2'):
            from niveles._11_spotify.arte.spotify_art import SpotifyArt
            paths.extend(SpotifyArt.SOURCES)
            from niveles._11_spotify.cinematicas.spotify_boss_intro_scene import SpotifyBossIntroScene
            from niveles._11_spotify.cinematicas.spotify_ending_scene import SpotifyEndingScene
            from niveles._11_spotify.cinematicas.spotify_entry_scene import SpotifyEntryScene
            paths.extend(path for path in SpotifyBossIntroScene.SOURCES if path not in paths)
            paths.extend(path for path in SpotifyEntryScene.SOURCES if path not in paths)
        if level_id in ('recycle','desktop','level1','level2'):
            from niveles._10_papelera.arte.recycle_art import RecycleArt
            paths.extend(RecycleArt.SOURCES)
            from niveles._10_papelera.cinematicas.recycle_boss_intro_scene import RecycleBossIntroScene
            from niveles._10_papelera.cinematicas.recycle_entry_scene import RecycleEntryScene
            from niveles._10_papelera.cinematicas.recycle_ending_scene import RecycleEndingScene
            paths.extend(path for path in (*RecycleBossIntroScene.SOURCES,*RecycleEntryScene.SOURCES,*RecycleEndingScene.SOURCES) if path not in paths)
        if level_id in ('excel','word','desktop','level1','level2'):
            from niveles._09_excel.arte.excel_art import ExcelArt
            paths.extend(ExcelArt.SOURCES)
            from niveles._09_excel.cinematicas.excel_entry_scene import ExcelEntryScene
            from niveles._09_excel.cinematicas.excel_boss_intro_scene import ExcelBossIntroScene
            from niveles._09_excel.cinematicas.excel_ending_scene import ExcelEndingScene
            paths.extend(path for path in ExcelEntryScene.SOURCES if path not in paths)
        if level_id in ('word', 'desktop', 'level1', 'level2'):
            from niveles._08_word.arte.word_art import WordArt
            paths.extend(WordArt.SOURCES)
        if level_id in ('offline', 'desktop', 'level1', 'level2'):
            from niveles._07_chrome.arte.offline_art import OfflineArt
            paths.extend(OfflineArt.SOURCES)
        if level_id in ('level1','level2','desktop','notepad'):
            from niveles._06_bloc.arte.letter_art import LetterArt
            paths.extend(LetterArt.SOURCES.values())
            from niveles._06_bloc.arte.notepad_finish_art import NotepadFinishArt
            paths.extend(NotepadFinishArt.SOURCES)
        if level_id in ('level1', 'level2', 'desktop', 'notepad'):
            from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
            paths.extend(path for path in NotepadCinematicScene.SOURCES if path not in paths)
        if level_id in ('desktop', 'offline', 'level1', 'level2'):
            from niveles._07_chrome.cinematicas.offline_entry_scene import OfflineEntryScene
            paths.extend(path for path in OfflineEntryScene.SOURCES if path not in paths)
        if level_id in ('word', 'desktop', 'level1', 'level2'):
            from niveles._08_word.cinematicas.word_entry_scene import WordEntryScene
            from niveles._08_word.cinematicas.word_ending_scene import WordEndingScene
            paths.extend(path for path in WordEntryScene.SOURCES if path not in paths)
        if level_id in ('level1','level2'):
            from niveles._02_castillo.cinematicas.clip_discovery_scene import ClipDiscoveryScene
            paths.extend(path for path in ClipDiscoveryScene.SOURCES if path not in paths)
        if level_id == "level1":
            from niveles._02_castillo.cinematicas.castle_entry_scene import CastleEntryScene
            from niveles._02_castillo.cinematicas.guardian_intro_scene import GuardianIntroScene
            paths.extend(CastleEntryScene.SOURCES)
            paths.append(GuardianIntroScene.BACKGROUND)
            paths += [
                "art/pradera/fondo_v1.png", "art/pradera/terreno_fuente_v2.png",
                "art/pradera/decoracion_fuente_v1.png",
                "art/pradera/relleno_tierra_fuente_v1.png",
                "art/castillo/terreno_fuente_v1.png",
                "art/interactivos/aldeano_cartel_fuente_v1.png",
                "art/cinematicas/pix_manos_pov_v1.png",
                "art/cinematicas/pix_brazo_izquierdo_pov_v2.png",
                "art/enemigos/slime_fuente_v1.png",
                "art/enemigos/murcielago_fuente_v1.png",
            ]
        if level_id == "level2":
            from niveles._02_castillo.cinematicas.guardian_intro_scene import GuardianIntroScene
            from general.ui.pov_arms import PovArms
            paths += list(PovArms.SOURCES)
            paths.append(GuardianIntroScene.BACKGROUND)
            paths += ["art/castillo/fondo_v1.png", "art/castillo/terreno_fuente_v1.png",
                      "art/enemigos/guardia_antorcha_fuente_v1.png",
                      "art/enemigos/guardian_fase1_fuente_v1.png",
                      "art/enemigos/guardian_fase2_fuente_v1.png",
                      "art/interactivos/aldeano_cartel_fuente_v1.png"]
        if level_id in ("level1", "level2", "desktop", "notepad", "offline", "word", "excel"):
            if level_id in ('level2', 'desktop'):
                paths += ['art/escritorio/fondo_v1.png', 'art/escritorio/iconos_fuente_v1.png']
                paths.append('art/escritorio/cursor_fuente_v1.png')
                paths += [f'art/escritorio/{name}_original.png' for name in ('spotify', 'whatsapp', 'firefox')]
            if level_id in ('level1', 'level2'):
                paths.append("art/interactivos/pinchos_fuente_v1.png")
            character = (candidate if candidate is not None else game.save)["character"]
            paths += [
                f"art/personajes/{character}_caminar_fuente_v1.png",
                f"art/personajes/{character}_reposo_fuente_v1.png",
                f"art/personajes/{character}_aereo_fuente_v1.png",
                f"art/personajes/{character}_dash_fuente_v1.png",
                f"art/personajes/{character}_ataque1_fuente_v1.png",
                f"art/personajes/{character}_ataque2_fuente_v1.png",
                f"art/personajes/{character}_ataque3_fuente_v1.png",
                f"art/personajes/{character}_dano_fuente_v1.png",
                f"art/personajes/{character}_muerte_fuente_v1.png",
                f"art/personajes/{character}_clip_fuente_v1.png",
            ]
        if level_id == 'level1':
            paths.append('art/escritorio/cursor_fuente_v1.png')
        if level_id in ('level1', 'level2'):
            from niveles._05_escritorio.cinematicas.crash_scene import CrashScene
            from general.fx.pixelfx_wipe import PixelFXWipe
            paths += list(CrashScene.CONTACT_SOURCES)
            paths.append(PixelFXWipe.SHEET)
        self.jobs = [
            ("Preparando recursos", lambda path=path: game.assets.image(path)) for path in paths
        ]
        if level_id == 'whatsapp':
            self.jobs.extend(('Preparando las voces',lambda name=name:game.assets.sound(f'sounds/{name}'))
                             for name in ChatCinematicScene.SOUNDS)
        if level_id == 'explorer':
            self.jobs.extend(('Preparando el archivo',lambda name=name:game.assets.sound(f'sounds/{name}'))
                             for name in ExplorerCinematicScene.SOUNDS)
        if level_id in ('recycle','desktop','level1','level2'):
            from niveles._10_papelera.escena import RecycleScene
            self.jobs.extend(('Preparando la Papelera',lambda name=name: game.assets.sound(f'sounds/{name}'))
                             for name in set(RecycleScene.BOSS_SOUNDS.values())|set(RecycleBossIntroScene.SOUNDS)|set(RecycleEndingScene.SOUNDS)|set(RecycleEntryScene.SOUNDS))
        if level_id in ('excel','desktop','level1','level2'):
            self.jobs.extend(('Preparando Excel',lambda name=name: game.assets.sound(f'sounds/{name}'))
                             for name in set(ExcelEntryScene.SOUNDS+ExcelBossIntroScene.SOUNDS+ExcelEndingScene.SOUNDS))
        if level_id in ('word', 'desktop', 'level1', 'level2'):
            self.jobs.extend(('Preparando Word', lambda name=name: game.assets.sound(f'sounds/{name}'))
                             for name in set(WordEntryScene.SOUNDS + WordEndingScene.SOUNDS))
        if level_id in ('level1', 'level2', 'desktop', 'notepad'):
            self.jobs.extend(('Preparando el documento', lambda name=name: game.assets.sound(f'sounds/{name}'))
                             for name in NotepadCinematicScene.SOUNDS)
        if level_id in ('desktop', 'offline', 'level1', 'level2'):
            from niveles._07_chrome.escena import OfflineScene
            self.jobs.extend(('Preparando ataques de Chrome', lambda name=name: game.assets.sound(f'sounds/{name}'))
                             for name in set(OfflineScene.ATTACK_SOUNDS.values()))
            from niveles._07_chrome.cinematicas.offline_ending_scene import OfflineEndingScene
            self.jobs.extend(('Preparando Chrome', lambda name=name: game.assets.sound(f'sounds/{name}'))
                             for name in set(OfflineEntryScene.SOUNDS+OfflineEndingScene.SOUNDS))
        if level_id == 'level1':
            from niveles._01_pradera.cinematicas.villager_scene import VillagerScene
            self.jobs.extend(('Preparando el encuentro', lambda name=name: game.assets.sound(f'sounds/{name}'))
                             for name in VillagerScene.SOUNDS)
            self.jobs.extend(('Preparando el castillo', lambda name=name: game.assets.sound(f'sounds/{name}'))
                             for name in CastleEntryScene.SOUNDS)
        if level_id in ('level1', 'level2'):
            from niveles._02_castillo.cinematicas.guardian_defeat_scene import GuardianDefeatScene
            self.jobs.extend(('Preparando el descubrimiento',lambda name=name:game.assets.sound(f'sounds/{name}'))
                             for name in ClipDiscoveryScene.SOUNDS)
            self.jobs.extend(('Preparando el rescate', lambda name=name: game.assets.sound(f'sounds/{name}'))
                             for name in CrashScene.SOUNDS)
            self.jobs.extend(('Preparando al guardian', lambda name=name: game.assets.sound(f'sounds/{name}'))
                             for name in set(GuardianIntroScene.SOUNDS + GuardianDefeatScene.SOUNDS))
        if candidate is not None and level_id == 'level1':
            from niveles._00_inicio.cinematicas.opening_scene import ACTION_SOURCES, CUES
            self.jobs.extend(('Preparando el prologo', lambda path=path: game.assets.image(path))
                             for path in ACTION_SOURCES)
            self.jobs.extend(('Preparando el ambiente', lambda name=name: game.assets.sound(f'sounds/{name}'))
                             for name in ('intro_room.wav', *(name for _, name in CUES)))
        self.jobs.insert(0, ("Recuperando el mundo", self._load_boot_background))
        if level_id in ('spotify','recycle','desktop','level1','level2'):
            from niveles._11_spotify.escena import SpotifyScene
            self.jobs.extend(('Preparando el pulso',lambda name=name: game.assets.sound(f'sounds/{name}')) for name in set(SpotifyScene.SOUNDS+SpotifyBossIntroScene.SOUNDS+SpotifyEndingScene.SOUNDS+SpotifyEntryScene.SOUNDS))
            from general.core.spotify_music import SpotifyMusic
            self.jobs.extend(('Preparando la partitura',lambda name=name: game.assets.sound(f'music/{name}'))
                             for name in (*SpotifyMusic.TRACKS,'spotify_restored.wav'))
        if level_id in ('level1', 'level2', 'desktop'):
            self.jobs.append(('Preparando iconos de Windows', installed_icons))
        self.jobs.append(("Preparando el nivel", self._build))
        self.jobs.append(("Preparando el escenario", self._prepare_presentation))

    def _load_boot_background(self) -> None:
        source = self.game.assets.image(LoadingArt.BACKGROUND)
        if min(source.get_size()) > 100:
            self.boot_background = source

    def _build(self) -> None:
        previous = self.game.save
        if self.candidate is not None:
            self.game.save = self.candidate
        try:
            if self.level_id == "menu":
                from general.scenes.title_scene import TitleScene
                self.ready = TitleScene(self.game)
            elif self.level_id == "desktop":
                self.ready = DesktopScene(self.game)
            elif self.level_id in s.NIVELES:
                self.ready = open_level(self.game, self.level_id)
            else:
                raise ValueError("Nivel desconocido")
        finally:
            self.game.save = previous

    def _prepare_presentation(self) -> None:
        previous = self.game.save
        if self.candidate is not None:
            self.game.save = self.candidate
        try:
            if self.ready is None:
                raise ValueError("El nivel no está preparado")
            # Calienta las cachés sin publicar un fotograma del nivel antes de su entrada.
            prepared = pygame.Surface(self.game.presentation.get_size())
            if not self.ready.draw_presentation(prepared):
                logical = pygame.Surface(self.game.surface.get_size())
                self.ready.draw(logical)
        finally:
            self.game.save = previous

    def _activate(self) -> None:
        if self.ready is None:
            raise ValueError("El nivel no está preparado")
        destination = self.ready
        if self.candidate is not None and self.level_id == "level1":
            from niveles._00_inicio.cinematicas.opening_scene import OpeningScene
            destination = OpeningScene(self.game, self.ready, character=self.candidate['character'])
        if self.candidate is not None:
            if not save.write(self.candidate):
                raise OSError("No se pudo guardar la partida nueva")
            self.game.save = self.candidate
            self.game.scenes.pop()  # Quita carga; el selector se sustituye por el nivel.
        if self.level_id != 'menu' and self.game.audio.current_music == 'title.wav':
            self.game.audio.stop_music(fade_ms=180)
        if self.level_id == 'menu':
            destination.time = self.time
        self.game.scenes.replace(destination)

    def update(self, dt: float) -> None:
        if self.shown and not self.error:
            self.elapsed += max(0, dt)
        if not self.game.reduce_effects:
            self.time += dt
        if self.game.input.pressed("pause"):
            self.game.scenes.pop()
            return
        if self.error:
            if self.level_id == "menu" and self.game.input.pressed("confirm"):
                self.error = ""
                self.completed = 0
                self.ready = None
                self.complete_shown = False
                self.elapsed = 0.0
                self.status = "Reintentando la carga"
            return
        if not self.shown:
            return  # El primer dibujo debe existir antes de comenzar el trabajo.
        deadline = time.perf_counter() + CARGA_PRESUPUESTO
        try:
            while self.completed < len(self.jobs) and time.perf_counter() < deadline:
                self.status, job = self.jobs[self.completed]
                job()
                self.completed += 1
            pending_input = pygame.event.peek((pygame.QUIT, pygame.KEYDOWN, pygame.JOYBUTTONDOWN))
            complete = self.completed == len(self.jobs)
            boot_ready = self.complete_shown and self.elapsed + 1e-8 >= self.ARRANQUE_DURACION
            if complete and not pending_input and (self.level_id != "menu" or boot_ready):
                self._activate()
        except (OSError, ValueError, pygame.error, ParseError) as error:
            log.warning("No se pudo preparar %s: %s", self.level_id, error)
            self.error = "No se pudo cargar. Tu partida sigue intacta."

    def _content(self, surface: pygame.Surface) -> None:
        ratio = self.completed / max(1, len(self.jobs))
        status = self.status
        if self.level_id == 'menu' and not self.error:
            ratio = min(ratio, self.elapsed / self.ARRANQUE_DURACION)
            phrases = ('Una pradera. Un castillo. Una promesa.',
                       'Un mundo que nunca llegó a terminarse.',
                       'Algo se mueve al otro lado de la pantalla.',
                       'Tu lugar en la historia sigue vacío.')
            status = phrases[min(3, int(self.elapsed / (self.ARRANQUE_DURACION / 4)))]
        elif ratio == 1:
            status = 'Todo listo'
        self.art.draw(surface, self.boot_background, ratio, status, self.error,
                      self.level_id == 'menu', self.time, self.game.reduce_effects)
        if not self.error and self.level_id == 'menu' and self.completed == len(self.jobs):
            self.complete_shown = True

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(s.COLOR_CONTORNO)
        self._content(surface)
        self.shown = True

    def draw_presentation(self, surface: pygame.Surface) -> bool:
        self._content(surface)
        return True
