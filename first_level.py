import arcade
import random
from player import Player


MAP_PATH = "arcade3/level.tmx"
TILE_SCALING = 3.0
PLAYER_SCALING = 3.5
GRAVITY = 1
PLAYER_SPEED = 1
JUMP_SPEED = 1
LADDER_SPEED = 1

DRAW_ITEMS = [
    "background",
    "overlay",
    "untouched_walls",
    "pool",
    "walls",
    "bonus_portal_active",
    "bonus_portal_active",
    "illusion",
    "portal_none",
    "portal_active",
    "lazer_active",
    "lazer_none",
    "decor",
    "hazards",
    "switch",
    "keys",
    "bonus_key",
    "ladders"
]


class FirstLevel(arcade.Window):
    def __init__(self):
        super.__init__(1280, 720, 'Neon Branch')
        self.scene = None
        self.player = None
        self.player_list = None
        self.physics = None

        self.start_x = 150
        self.start_y = 350

        self.lives = 3
        self.keys_found = 0
        self.total_keys = 3
        self.lasers_on = True
        self.portal_on = False
        self.bonus_portal_on = False

        self.world_camera = arcade.Camera2D()
        self.gui_camera = arcade.Camera2D()

        self.hit_boxes = False
        self.illusion = True

    def setup(self):
        tile_map = arcade.load_tilemap(MAP_PATH, scaling=TILE_SCALING)
        self.scene = arcade.Scene.from_tilemap(tile_map)

        self.width = tile_map.width * tile_map.tile_width * TILE_SCALING
        self.height = tile_map.height * tile_map.tile_height * TILE_SCALING

        self.player = Player(scale=PLAYER_SCALING)
        self.player.center_x = self.start_x
        self.player.center_y = self.start_y
        self.player_list = arcade.SpriteList()
        self.player_list.append(self.player)

        self.physics = arcade.PhysicsEnginePlatformer(
            player_sprite=self.player,
            walls=self.scene["walls"],
            ladders=self.scene["ladders"],
            gravity_constant=GRAVITY
        )

        self.lives = 3
        self.keys_found = 0
        self.lasers_on = True
        self.portal_on = False
        self.bonus_portal_on = False

    def on_draw(self):
        self.clear()

        self.world_camera.use()

        for item in DRAW_ITEMS:
            if self.portal_on and item == "portal_none":
                continue
            elif not self.portal_on and item == "portal_active":
                continue

            if self.bonus_portal_on and item == "bonus_portal_none":
                continue
            elif not self.bonus_portal_on and item == "bonus_portal_active":
                continue

            if item == "illusion":
                continue

            if self.lazer_on and item == "lazer_none":
                continue
            elif not self.lazer_on and item == "lazer_active":
                continue

            self.scene[item].draw()

        self.player_list.draw()

        self.scene["illusion"].draw()

        if self.hit_boxes:
            self.player_list.draw_hit_boxes(arcade.color.GREEN, line_thickness=2)
            self.scene["walls"].draw_hit_boxes(arcade.color.YELLOW, line_thickness=2)

            if self.illusion:
                self.scene["illusion"].draw_hit_boxes(arcade.color.YELLOW, line_thickness=2)

            self.scene["hazards"].draw_hit_boxes(arcade.color.RED, line_thickness=2)
            self.scene["lazer_active"].draw_hit_boxes(arcade.color.RED, line_thickness=2)

        # к переключателю лазера добавить подсказку на какую кнопку нажать

        self.gui_camera.use()

        # нарисовать и вывести жизни и ключи 

        



