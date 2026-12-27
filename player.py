import arcade

class Player(arcade.Sprite):
    def __init__(self, scale: float = 2.0):
        super().__init__(scale=scale)
        self.facing_right = True
        self.cur_texture = 0
        self.time_counter = 0.0

        base_path = "arcade3/assets/3 cyborg"

        self.idle_pairs = self.load_strip(f"{base_path}/Cyborg_idle.png", 4)
        self.walk_pairs = self.load_strip(f"{base_path}/Cyborg_run.png", 6)
        self.jump_pairs = self.load_strip(f"{base_path}/Cyborg_jump.png", 4)
        self.climb_pairs = self.load_strip(f"{base_path}/Cyborg_climb.png", 6)

        self.texture = self.idle_pairs[0][0]

    def load_strip(self, path, frame_count):
        sheet = arcade.load_spritesheet(path)
        textures = sheet.get_texture_grid(size=(48, 48), columns=frame_count, count=frame_count)
        return [(tex, tex.flip_left_right()) for tex in textures]

    def update_animation(self, delta_time, on_ladder):
        if self.change_x < 0 and self.facing_right:
            self.facing_right = False
        elif self.change_x > 0 and not self.facing_right:
            self.facing_right = True

        if self.facing_right:
            direction = 0
        else:
            direction = 1

        if on_ladder:
            current_list = self.climb_pairs
            anim_speed = 0.12
            if self.change_y == 0:
                self.texture = current_list[0][direction]
                return
        elif self.change_y != 0:
            current_list = self.jump_pairs
            anim_speed = 0.10
        elif self.change_x == 0:
            current_list = self.idle_pairs
            anim_speed = 0.15
        else:
            current_list = self.walk_pairs
            anim_speed = 0.08

        self.time_counter += delta_time
        if self.time_counter >= anim_speed:
            self.time_counter = 0.0
            self.cur_texture = (self.cur_texture + 1) % len(current_list)
            self.texture = current_list[self.cur_texture][direction]