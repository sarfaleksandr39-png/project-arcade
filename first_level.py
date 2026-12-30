import arcade
import random
from player import Player
from win_view import WinView
from game_over_view import GameOverView
from pause_view import PauseView
from bonus_level_view import BonusLevelView


MAP_PATH = "arcade3/level.tmx"
TILE_SCALING = 3.0
PLAYER_SCALING = 3.5
GRAVITY = 0.5
PLAYER_SPEED = 10
JUMP_SPEED = 18
LADDER_SPEED = 6
CAMERA_LERP = 0.15
DEADZONE_X = 100
DEADZONE_Y = 60

DRAW_ITEMS = [
    "background",
    "overlay",
    "untouched_walls",
    "pool",
    "walls",
    "bonus_portal_active",
    "bonus_portal_none",
    "illusion",
    "portal_none",
    "portal_active",
    "laser_active",
    "laser_none",
    "decor",
    "hazards",
    "switch",
    "keys",
    "bonus_key",
    "ladders"
]


class FirstLevel(arcade.Window):
    def __init__(self):
        super().__init__(1280, 720, 'Neon Branch')
        self.scene = None
        self.player = None
        self.player_list = None
        self.physics = None
        self.hearts = None
        self.red_chips = None
        self.bonus_chip_list = None
        self.pause_btn_list = None

        self.start_x = 150
        self.start_y = 350

        self.lives = 3
        self.not_keys_found = 3
        self.total_keys = 3
        self.laser_on = True
        self.portal_on = False
        self.bonus_portal_on = False
        self.bonus_chip = False

        self.world_camera = arcade.Camera2D()
        self.gui_camera = arcade.Camera2D()

        self.cam_target_x = None
        self.cam_target_y = None
        
        self.hit_boxes = False
        self.illusion = True

        self.time_text = None
        self.timer = 0.0

        self.switch_on = False

        self.is_fading = False
        self.fade_alpha = 0

        self.cutscene_phase = 0
        self.manifest_alpha = 255

        self.shake_timer = 0.0
        self.portal_cam_x = 1344 * TILE_SCALING
        self.portal_cam_y = 352 * TILE_SCALING

    def setup(self):
        tile_map = arcade.load_tilemap(MAP_PATH, scaling=TILE_SCALING)
        self.scene = arcade.Scene.from_tilemap(tile_map)

        self.map_width = tile_map.width * tile_map.tile_width * TILE_SCALING
        self.map_height = tile_map.height * tile_map.tile_height * TILE_SCALING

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

        self.time_text = arcade.Text(
            "",
            x=200,
            y=700,
            color=arcade.color.WHITE,
            font_size=24,
            anchor_x="left",
            anchor_y="center",
        )

        self.switch_text = arcade.Text(
            "Press E to disable the laser",
            x=880 * TILE_SCALING,
            y=220 * TILE_SCALING,
            color=arcade.color.WHITE,
            font_size=16,
            anchor_x="left",
            anchor_y="center",
        )
        
        self.hearts = arcade.SpriteList()
        self.red_chips = arcade.SpriteList()
        self.bonus_chip_list = arcade.SpriteList()

        self.cam_target_x = self.player.center_x
        self.cam_target_y = self.player.center_y
        self.world_camera.position = (self.cam_target_x, self.cam_target_y)

        self.pause_btn = arcade.Sprite("arcade3/assets/pause.png")
        self.pause_btn.center_x = self.width - 40
        self.pause_btn.center_y = self.height - 40
        self.pause_btn_list = arcade.SpriteList()
        self.pause_btn_list.append(self.pause_btn)

        self.lives = 3
        self.not_keys_found = 3
        self.laser_on = True
        self.portal_on = False
        self.bonus_portal_on = False
        self.bonus_chip = False

        self.timer = 0.0
        self.is_fading = False
        self.fade_alpha = 0

        self.cutscene_phase = 0
        self.manifest_alpha = 255

        self.shake_timer = 0.0
        self.portal_cam_x = 1344 * TILE_SCALING
        self.portal_cam_y = 352 * TILE_SCALING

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

            if self.laser_on and item == "laser_none":
                continue
            elif not self.laser_on and item == "laser_active":
                continue

            self.scene[item].draw(pixelated=True)

        self.player_list.draw(pixelated=True)

        self.scene["illusion"].draw(pixelated=True)

        if self.hit_boxes:
            self.player_list.draw_hit_boxes(arcade.color.GREEN, line_thickness=2)
            self.scene["walls"].draw_hit_boxes(arcade.color.YELLOW, line_thickness=2)

            if self.illusion:
                self.scene["illusion"].draw_hit_boxes(arcade.color.YELLOW, line_thickness=2)

            self.scene["hazards"].draw_hit_boxes(arcade.color.RED, line_thickness=2)
            self.scene["laser_active"].draw_hit_boxes(arcade.color.RED, line_thickness=2)
            self.pause_btn_list.draw_hit_boxes(arcade.color.CYAN, line_thickness=2)

        if self.switch_on:
            self.switch_text.draw()

        self.gui_camera.use()

        self.hearts.draw(pixelated=True)
        self.red_chips.draw(pixelated=True)
        self.bonus_chip_list.draw(pixelated=True)
        self.time_text.draw()
        self.pause_btn_list.draw(pixelated=True)

        if self.is_fading:
            arcade.draw_lbwh_rectangle_filled(
                0, 0, self.width, self.height, (0, 0, 0, int(self.fade_alpha))
            )

        if self.cutscene_phase in (2, 3):
            arcade.draw_lbwh_rectangle_filled(
                0, 0, self.width, self.height, (255, 255, 255, int(self.manifest_alpha))
            )
             
    def on_update(self, delta_time):
        for item in DRAW_ITEMS:
            self.scene[item].update_animation(delta_time)

        if self.player.is_dead:
            death_finished = self.player.update_animation(delta_time)
            if death_finished:
                self.player.is_dead = False
                self.lives -= 1
                if self.lives <= 0:
                    self.player.change_x = 0
                    self.player.change_y = 0
                    game_over_view = GameOverView(self)
                    self.window.show_view(game_over_view)
                else:
                    self.player.center_x = self.start_x
                    self.player.center_y = self.start_y
                    self.cam_target_x = self.start_x
                    self.cam_target_y = self.start_y
            return

        self.physics.update()
        self.player.update_animation(delta_time, on_ladder=self.physics.is_on_ladder())

        self.player.left = max(0, self.player.left)
        self.player.right = min(self.map_width, self.player.right)

        self.update_camera()
        self.shaker(delta_time)

        self.hearts.clear()
        self.red_chips.clear()
        self.bonus_chip_list.clear()

        for dist in range(self.lives):
            self.f_heart = arcade.Sprite("arcade3/assets/heart_red_64x64.png")
            self.f_heart.center_x = 32 + 64 * dist
            self.f_heart.center_y = 688
            self.hearts.append(self.f_heart)

        cur_lives = self.lives
        while cur_lives != 3:
            self.f_heart = arcade.Sprite("arcade3/assets/heart_empty_64x64.png")
            self.f_heart.center_x = 32 + 64 * cur_lives
            self.f_heart.center_y = 688
            self.hearts.append(self.f_heart)
            cur_lives += 1

        rest1 = 0
        for dist in range(3):
            self.f_chip = arcade.Sprite("arcade3/assets/chip_gold_dark_unassembled_32x32.png")
            self.f_chip.center_x = 32 + 32 * dist + rest1 * 8
            self.f_chip.center_y = 640
            self.red_chips.append(self.f_chip)
            rest1 += 1

        rest2 = 0
        for item in range(self.total_keys - self.not_keys_found):
            self.f_chip = arcade.Sprite("arcade3/assets/chip_red_assembled_32x32.png")
            self.f_chip.center_x = 32 + 32 * item + rest2 * 8
            self.f_chip.center_y = 640
            self.red_chips.append(self.f_chip)
            rest2 += 1
        
        if self.bonus_chip:
            self.f_bonus_chip = arcade.Sprite("arcade3/assets/chip_gold_assembled_48x48.png")
            self.f_bonus_chip.center_x = 160
            self.f_bonus_chip.center_y = 635
            self.bonus_chip_list.append(self.f_bonus_chip)
        else:
            self.f_bonus_chip = arcade.Sprite("arcade3/assets/chip_gold_dark_unassembled_48x48.png")
            self.f_bonus_chip.center_x = 160
            self.f_bonus_chip.center_y = 635
            self.bonus_chip_list.append(self.f_bonus_chip)

        self.timer += delta_time
        minutes = int(self.timer // 60)
        seconds = self.timer % 60
        self.time_text.text = f"Time: {minutes:02d}:{seconds:05.2f}"

        check_illusion = arcade.check_for_collision_with_list(self.player, self.scene["illusion"])
        for wall in self.scene["illusion"]:
            if check_illusion:
                wall.alpha = 80
                self.illusion = False
            else:
                wall.alpha = 255
                self.illusion = True

        if arcade.check_for_collision_with_list(self.player, self.scene["switch"]):
            self.switch_on = True
        else:
            self.switch_on = False

        for item in arcade.check_for_collision_with_list(self.player, self.scene["keys"]):
            item.remove_from_sprite_lists()
            self.not_keys_found -= 1
            
            if self.not_keys_found == 0:
                self.cutscene_phase = 1
                self.shake_timer = 1.5
                self.player.change_x = 0
                self.player.change_y = 0

        if self.cutscene_phase == 1:
            if self.shake_timer <= 0:
                self.cutscene_phase = 2
                self.manifest_alpha = 0

        elif self.cutscene_phase == 2:
            self.manifest_alpha = min(255, self.manifest_alpha + 510 * delta_time)
            if self.manifest_alpha >= 255:
                self.portal_on = True
                self.cutscene_phase = 3

        elif self.cutscene_phase == 3:
            self.manifest_alpha = max(0, self.manifest_alpha - 255 * delta_time)
            if self.manifest_alpha <= 0:
                self.cutscene_phase = 0 

        for item in arcade.check_for_collision_with_list(self.player, self.scene["bonus_key"]):
            item.remove_from_sprite_lists()
            self.bonus_chip = True
            self.bonus_portal_on = True

        if self.bonus_portal_on and arcade.check_for_collision_with_list(self.player, self.scene["bonus_portal_active"]):
            self.is_fading = True

        if self.portal_on and arcade.check_for_collision_with_list(self.player, self.scene["portal_active"]):
            self.is_fading = True

        if self.is_fading:
            self.fade_alpha = min(255, self.fade_alpha + 255 * delta_time)
            if self.fade_alpha >= 255:
                if arcade.check_for_collision_with_list(self.player, self.scene["bonus_portal_active"]):
                    self.player.change_x = 0
                    self.player.change_y = 0
                    bonus_level_view = BonusLevelView(self)
                    self.window.show_view(bonus_level_view)
                    
                elif arcade.check_for_collision_with_list(self.player, self.scene["portal_active"]):
                    self.player.change_x = 0
                    self.player.change_y = 0
                    win_view = WinView(self)
                    self.window.show_view(win_view)

        if self.portal_on and arcade.check_for_collision_with_list(self.player, self.scene["portal_active"]):
            self.is_fading_main = True

        deadly_items = [arcade.check_for_collision_with_list(self.player, self.scene["hazards"]),]
        if self.laser_on:
            deadly_items.append(arcade.check_for_collision_with_list(self.player, self.scene["laser_active"]))

        if any(deadly_items):
            self.player.change_x = 0
            self.player.change_y = 0
            self.player.start_death()
        
    def update_camera(self):
        if self.cutscene_phase > 0:
            target_x = self.portal_cam_x
            target_y = self.portal_cam_y

            self.cam_target_x = self.player.center_x
            self.cam_target_y = self.player.center_y
        else:
            diff_x = self.player.center_x - self.cam_target_x
            if diff_x > DEADZONE_X:
                self.cam_target_x = self.player.center_x - DEADZONE_X
            elif diff_x < -DEADZONE_X:
                self.cam_target_x = self.player.center_x + DEADZONE_X

            diff_y = self.player.center_y - self.cam_target_y
            if diff_y > DEADZONE_Y:
                self.cam_target_y = self.player.center_y - DEADZONE_Y
            elif diff_y < -DEADZONE_Y:
                self.cam_target_y = self.player.center_y + DEADZONE_Y

            target_x = self.cam_target_x
            target_y = self.cam_target_y

        half_w = self.width / 2
        half_h = self.height / 2

        cam_x = max(half_w, min(target_x, self.map_width - half_w))
        cam_y = max(half_h, min(target_y, self.map_height - half_h))

        cur_x, cur_y = self.world_camera.position
        new_x = cur_x + (cam_x - cur_x) * CAMERA_LERP
        new_y = cur_y + (cam_y - cur_y) * CAMERA_LERP

        self.world_camera.position = (new_x, new_y)

    def shaker(self, delta_time, intensity=8):
        offset_x = 0
        offset_y = 0
        if self.shake_timer > 0:
            self.shake_timer -= delta_time
            offset_x = random.uniform(-intensity, intensity)
            offset_y = random.uniform(-intensity, intensity)

            cur_x, cur_y = self.world_camera.position
            self.world_camera.position = (cur_x + offset_x, cur_y + offset_y)
        
    def on_key_press(self, key, modifiers):
        if key == arcade.key.ESCAPE:
            if not (self.player.is_dead or self.is_fading or self.cutscene_phase > 0):
                self.player.change_x = 0
                self.player.change_y = 0
                pause_view = PauseView(self)
                self.window.show_view(pause_view)
            return
        
        if self.player.is_dead or self.is_fading or self.cutscene_phase > 0:
            return
    
        if key in (arcade.key.W, arcade.key.UP, arcade.key.SPACE):
            if self.physics.is_on_ladder():
                self.player.change_y = LADDER_SPEED
            elif self.physics.can_jump():
                self.player.change_y = JUMP_SPEED
        elif key in (arcade.key.S, arcade.key.DOWN):
            if self.physics.is_on_ladder():
                self.player.change_y = -LADDER_SPEED
        elif key in (arcade.key.A, arcade.key.LEFT):
            self.player.change_x = -PLAYER_SPEED
        elif key in (arcade.key.D, arcade.key.RIGHT):
            self.player.change_x = PLAYER_SPEED
        elif key == arcade.key.R:
            self.setup()

        if key in (arcade.key.LALT, arcade.key.RALT):
            self.hit_boxes = True

        if key == arcade.key.E and self.switch_on:
            self.laser_on = False
            self.switch_text.color = arcade.color.LIGHT_GREEN
            self.switch_text.text = 'Ok'

    def on_key_release(self, key, modifiers):
        if key in (arcade.key.A, arcade.key.LEFT, arcade.key.D, arcade.key.RIGHT):
            self.player.change_x = 0
        elif key in (arcade.key.W, arcade.key.UP, arcade.key.S, arcade.key.DOWN):
            if self.physics.is_on_ladder():
                self.player.change_y = 0

        if key in (arcade.key.LALT, arcade.key.RALT):
            self.hit_boxes = False

    def on_mouse_press(self, x, y, button, modifiers):
        if button == arcade.MOUSE_BUTTON_LEFT:
            if arcade.get_sprites_at_point((x, y), self.pause_btn_list):
                self.player.change_x = 0
                self.player.change_y = 0
                pause_view = PauseView(self)
                self.window.show_view(pause_view)

if __name__ == "__main__":
    app = FirstLevel()
    app.setup()
    arcade.run()

