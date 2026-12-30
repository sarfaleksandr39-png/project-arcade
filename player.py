import arcade


PLAYER_SCALING = 3.5


class Player(arcade.Sprite):
    def __init__(self, scale=3.5):
        super().__init__(scale=scale)
        self.facing_right = True
        self.cur_texture = 0
        self.counter = 0.0

        self.is_dead = False

        base_path = "arcade3/assets/3 cyborg"

        self.idle_pairs = self.load_strip(f"{base_path}/Cyborg_idle.png", 4)
        self.walk_pairs = self.load_strip(f"{base_path}/Cyborg_run.png", 6)
        self.jump_pairs = self.load_strip(f"{base_path}/Cyborg_jump.png", 4)
        self.climb_pairs = self.load_strip(f"{base_path}/Cyborg_climb.png", 6)
        self.death_pairs = self.load_strip(f"{base_path}/Cyborg_death.png", 6)

        self.texture = self.idle_pairs[0][0]

        self.hit_box_right = arcade.hitbox.HitBox([
            (-20 * PLAYER_SCALING, -24 * PLAYER_SCALING),
            (-2 * PLAYER_SCALING, -24 * PLAYER_SCALING),
            (-2 * PLAYER_SCALING, 12 * PLAYER_SCALING),
            (-20 * PLAYER_SCALING, 12 * PLAYER_SCALING),
        ])

        self.hit_box_left = arcade.hitbox.HitBox([
            (2 * PLAYER_SCALING, -24 * PLAYER_SCALING), 
            (20 * PLAYER_SCALING, -24 * PLAYER_SCALING),
            (20 * PLAYER_SCALING, 12 * PLAYER_SCALING),
            (2 * PLAYER_SCALING, 12 * PLAYER_SCALING),
        ])

        self.hit_box = self.hit_box_right

    def load_strip(self, path, count):
        sheet = arcade.load_spritesheet(path)
        textures = sheet.get_texture_grid(size=(48, 48), columns=count, count=count)
        return [(tex, tex.flip_left_right()) for tex in textures]

    def update_animation(self, delta_time, on_ladder=False):
        if self.facing_right:
            direction = 0
        else:
            direction = 1

        if self.is_dead:
            self.counter += delta_time
            if self.counter >= 0.12:
                self.counter = 0.0
                if self.cur_texture < len(self.death_pairs) - 1:
                    self.cur_texture += 1
                    self.texture = self.death_pairs[self.cur_texture][direction]
                else:
                    return True
            return False

        
        shift = 11 * self.scale_x * 2

        if self.change_x < 0 and self.facing_right:
            self.facing_right = False
            self.hit_box = self.hit_box_left 
            self.center_x -= shift 
        elif self.change_x > 0 and not self.facing_right:
            self.facing_right = True
            self.hit_box = self.hit_box_right
            self.center_x += shift

        if self.facing_right:
            direction = 0
        else:
            direction = 1

        if on_ladder:
            current_list = self.climb_pairs
            animation_speed = 0.12
            if self.change_y == 0:
                self.texture = current_list[0][direction]
                return
        elif self.change_y != 0:
            current_list = self.jump_pairs
            animation_speed = 0.10
        elif self.change_x == 0:
            current_list = self.idle_pairs
            animation_speed = 0.15
        else:
            current_list = self.walk_pairs
            animation_speed = 0.08

        self.counter += delta_time
        if self.counter >= animation_speed:
            self.counter = 0.0
            self.cur_texture = (self.cur_texture + 1) % len(current_list)
            self.texture = current_list[self.cur_texture][direction]

    def start_death(self):
        self.is_dead = True
        self.cur_texture = 0
        self.counter = 0.0

        if self.facing_right:
            direction = 0
        else:
            direction = 1

        self.texture = self.death_pairs[0][direction]
