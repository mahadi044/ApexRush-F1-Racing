from panda3d.core import (
    loadPrcFileData,
    AmbientLight,
    DirectionalLight,
    CardMaker,
    Vec4,
    Vec3,
)

from direct.showbase.ShowBase import ShowBase
from direct.gui.OnscreenText import OnscreenText
from apexrush.tracks.circuit import build_circuit
from apexrush.tracks.boundary import TrackBoundary
from apexrush.vehicles.car import create_f1_car
from apexrush.input.controls import CarControls
from apexrush.core.camera import FollowCamera
from apexrush.ui.hud import RacingHUD
from apexrush.ai.waypoints import RacingWaypoints
from apexrush.ai.manager import AIManager
from apexrush.race.manager import RaceManager
from apexrush.physics.collision import CollisionSystem
from apexrush.ui.main_menu import MainMenu
from apexrush.ui.pause_menu import PauseMenu
from apexrush.weather.manager import WeatherManager
from apexrush.weather.rain import RainEffect
from apexrush.weather.water_spray import WaterSpraySystem


# Panda3D Window Configuration
loadPrcFileData("", """
    window-title ApexRush: F1 Racing
    win-size 1280 720
    sync-video true
    show-frame-rate-meter false
    audio-library-name p3openal_audio
    framebuffer-multisample 1
    multisamples 4
""")


class ApexRushGame(ShowBase):

    def __init__(self):
        super().__init__()

        self.setup_window()
        self.setup_camera()
        self.setup_lighting()
        self.weather_manager = WeatherManager('Dry')
        self.setup_world()
        self.rain_effect = RainEffect(self)
        self.water_spray = WaterSpraySystem(self)
        self.setup_title()

        self.main_menu = MainMenu(
            self,
            self.race_manager,
            self.hud
        )

        self.pause_menu = PauseMenu(
            self,
            self.race_manager,
            self.hud,
            self.main_menu
        )

    # Window configuration
    def setup_window(self):
        self.setBackgroundColor(0.025, 0.035, 0.055, 1)

        properties = self.win.getProperties()
        print("ApexRush Game Window Initialized")
        print("Window:", properties.getXSize(), "x", properties.getYSize())

    # Camera configuration
    def setup_camera(self):
        self.disableMouse()

        self.camera.setPos(0, -125, 95)
        self.camera.lookAt(0, 0, 0)

        self.camLens.setFov(60)
        self.camLens.setNearFar(0.1, 1000)

    # Lighting configuration
    def setup_lighting(self):

        ambient = AmbientLight("ambient-light")
        ambient.setColor(Vec4(0.45, 0.45, 0.5, 1))

        ambient_node = self.render.attachNewNode(ambient)
        self.render.setLight(ambient_node)

        directional = DirectionalLight("directional-light")
        directional.setColor(Vec4(0.9, 0.9, 0.85, 1))
        directional.setDirection(Vec3(-1, 1, -2))

        directional_node = self.render.attachNewNode(directional)
        self.render.setLight(directional_node)

    # Basic 3D world
    def setup_world(self):

        ground = CardMaker("ground")
        ground.setFrame(-150, 150, -150, 150)

        ground_node = self.render.attachNewNode(
            ground.generate()
        )

        ground_node.setP(-90)
        ground_node.setZ(-0.5)
        ground_node.setTwoSided(True)
        ground_node.setColor(0.1, 0.45, 0.12, 1)

        self.track_node = build_circuit(self.render)
        self.track_boundary = TrackBoundary(self)
        self.player_car = create_f1_car(self.render, position=(45, -3, -0.42))
        self.controls = CarControls(self, self.player_car)
        self.follow_camera = FollowCamera(self, self.player_car)

        self.ai_waypoints = RacingWaypoints()
        self.ai_manager = AIManager(self, self.ai_waypoints, ai_count=6)

        self.collision_system = CollisionSystem(
            self,
            self.player_car,
            self.ai_manager
        )
        self.race_manager = RaceManager(
            self,
            self.player_car,
            self.ai_manager,
            self.controls
        )
        self.hud = RacingHUD(
            self,
            self.controls,
            self.race_manager
        )

    def apply_weather_visuals(self):
        asphalt = self.track_node.find("**/asphalt-road")

        if asphalt.isEmpty():
            print("WARNING: Asphalt node not found.")
            return

        # Rain remains disabled during menu and countdown.
        self.rain_effect.stop()

        if self.weather_manager.is_wet:
            asphalt.setColorScale(0.62, 0.70, 0.82, 1.0)
            print("WET TRACK VISUAL ENABLED")
        else:
            asphalt.clearColorScale()
            print("DRY TRACK VISUAL ENABLED")

    # Game title
    def setup_title(self):

        self.title = OnscreenText(
            text="APEXRUSH",
            pos=(-1.25, 0.88),
            scale=0.075,
            fg=(0.0, 0.85, 0.75, 1),
            align=0,
            mayChange=False
        )

        self.subtitle = OnscreenText(
            text="FORMULA RACING",
            pos=(-1.25, 0.79),
            scale=0.035,
            fg=(0.85, 0.9, 0.95, 1),
            align=0,
            mayChange=False
        )


def start_game():

    game = ApexRushGame()
    game.run()


if __name__ == "__main__":
    start_game()




