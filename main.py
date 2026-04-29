import arcade
import tempfile
import math
from pathlib import Path
from PIL import Image

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
SCREEN_TITLE = "Маленький принц: возвращение к розе"

PLAYER_SPEED = 4.5
GRAVITY = 0.8
JUMP_SPEED = 15
ANIMATION_SPEED = 0.06

STAR_BOUNCE_SPEED = 2.0
STAR_BOUNCE_HEIGHT = 8
STAR_SCALE = 0.025
STAR_COLLECTED_SCALE = 0.1
STAR_COLLECT_ANIM_SPEED = 0.002

CAMERA_ZOOM_DELAY = 3.0      # секунд показываем весь уровень
CAMERA_ZOOM_SPEED = 0.02     # скорость приближения
CAMERA_TARGET_ZOOM = 1.3     # во сколько раз приблизить
CAMERA_FOLLOW_SPEED = 0.08    # плавность следования за героем

BASE_DIR = Path(__file__).resolve().parent
TEMP_DIR = Path(tempfile.gettempdir()) / "little_prince_temp"
TEMP_DIR.mkdir(exist_ok=True)


def file_path(name):
    return BASE_DIR / name


def make_mirrored(name):
    source = file_path(name)
    target = TEMP_DIR / f"{Path(name).stem}_mirror.png"

    with Image.open(source) as img:
        flipped = img.transpose(Image.FLIP_LEFT_RIGHT)
        flipped.save(target)

    return str(target)


def load_texture_set(name):
    right = arcade.load_texture(str(file_path(name)))
    left = arcade.load_texture(make_mirrored(name))
    return right, left


class Star:
    def __init__(self, sprite, base_y):
        self.sprite = sprite
        self.base_y = base_y
        self.collected = False
        self.timer = 0


class GameWindow(arcade.Window):

    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)

        # ---------- ФОН ----------
        self.background_list = arcade.SpriteList()
        background = arcade.Sprite(str(file_path("level1.png")))
        background.center_x = SCREEN_WIDTH / 2
        background.center_y = SCREEN_HEIGHT / 2
        background.width = SCREEN_WIDTH
        background.height = SCREEN_HEIGHT
        self.background_list.append(background)

        # ---------- ТЕКСТУРЫ ----------
        self.stay_start = load_texture_set("LittlePrince_stay1.png")
        self.stay_idle = load_texture_set("LittlePrince_stay2.png")

        self.walk = [load_texture_set(f"LittlePrince_walk{i}.png") for i in range(1, 7)]
        self.jump = [load_texture_set(f"LittlePrince_jump{i}.png") for i in range(1, 6)]

        # ---------- ИГРОК ----------
        self.player = arcade.Sprite()
        self.player.scale = 0.08
        self.player.texture = self.stay_start[0]
        self.player.center_x = 650

        self.player_list = arcade.SpriteList()
        self.player_list.append(self.player)

        # ---------- ПЛАТФОРМЫ ----------
        self.platforms = arcade.SpriteList()

        self.floor = arcade.SpriteSolidColor(SCREEN_WIDTH, 20, arcade.color.WHITE)
        self.floor.center_x = SCREEN_WIDTH / 2
        self.floor.center_y = 20
        self.floor.visible = False
        self.platforms.append(self.floor)

        p1 = arcade.SpriteSolidColor(200, 20, arcade.color.WHITE)
        p1.center_x = 1070
        p1.center_y = 130
        p1.visible = False
        self.platforms.append(p1)

        p2 = arcade.SpriteSolidColor(510, 20, arcade.color.WHITE)
        p2.center_x = 600
        p2.center_y = 218
        p2.visible = False
        self.platforms.append(p2)

        p3 = arcade.SpriteSolidColor(100, 20, arcade.color.WHITE)
        p3.center_x = 245
        p3.center_y = 318
        p3.visible = False
        self.platforms.append(p3)

        p4 = arcade.SpriteSolidColor(40, 20, arcade.color.WHITE)
        p4.center_x = 1005
        p4.center_y = 300
        p4.visible = False
        self.platforms.append(p4)

        p5 = arcade.SpriteSolidColor(40, 20, arcade.color.WHITE)
        p5.center_x = 1167
        p5.center_y = 375
        p5.visible = False
        self.platforms.append(p5)

        p6 = arcade.SpriteSolidColor(40, 20, arcade.color.WHITE)
        p6.center_x = 1005
        p6.center_y = 455
        p6.visible = False
        self.platforms.append(p6)

        p7 = arcade.SpriteSolidColor(60, 20, arcade.color.WHITE)
        p7.center_x = 875
        p7.center_y = 540
        p7.visible = False
        self.platforms.append(p7)

        p8 = arcade.SpriteSolidColor(220, 20, arcade.color.WHITE)
        p8.center_x = 690
        p8.center_y = 515
        p8.visible = False
        self.platforms.append(p8)

        p9 = arcade.SpriteSolidColor(2, 30, arcade.color.WHITE)
        p9.center_x = 672
        p9.center_y = 539
        p9.visible = False
        self.platforms.append(p9)

        p10 = arcade.SpriteSolidColor(40, 20, arcade.color.WHITE)
        p10.center_x = 407
        p10.center_y = 520
        p10.visible = False
        self.platforms.append(p10)

        p11 = arcade.SpriteSolidColor(170, 20, arcade.color.WHITE)
        p11.center_x = 135
        p11.center_y = 520
        p11.visible = False
        self.platforms.append(p11)

        p12 = arcade.SpriteSolidColor(2, 90, arcade.color.WHITE)
        p12.center_x = 170
        p12.center_y = 400
        p12.visible = False
        self.platforms.append(p12)

        p13 = arcade.SpriteSolidColor(2, 250, arcade.color.WHITE)
        p13.center_x = 270
        p13.center_y = 125
        p13.visible = False
        self.platforms.append(p13)

        # герой стоит на полу
        self.player.bottom = self.floor.top

        # ---------- ЗВЁЗДЫ ----------
        self.star_texture = arcade.load_texture(str(file_path("star.png")))
        self.yesstar_texture = arcade.load_texture(str(file_path("yesstar.png")))

        self.star_list = arcade.SpriteList()
        self.stars = []

        star_positions = [
            (245, 360),   # звезда 1 — подставь свои координаты
            (670, 590),   # звезда 2 — подставь свои координаты
            (1140, 175),   # звезда 3 — подставь свои координаты
        ]

        for x, y in star_positions:
            sprite = arcade.Sprite()
            sprite.texture = self.star_texture
            sprite.scale = STAR_SCALE
            sprite.center_x = x
            sprite.center_y = y
            self.star_list.append(sprite)

            star = Star(sprite, y)
            self.stars.append(star)

        self.bounce_timer = 0

        # ---------- СЧЁТЧИК ЗВЁЗД В УГЛУ ----------
        self.nostar_texture = arcade.load_texture(str(file_path("nostar.png")))
        self.star_texture_icon = arcade.load_texture(str(file_path("star.png")))

        self.star_icons = arcade.SpriteList()
        self.star_icon_sprites = []

        for i in range(3):
            icon = arcade.Sprite()
            icon.texture = self.nostar_texture
            icon.scale = 0.05
            icon.center_x = SCREEN_WIDTH - 190 + i * 70
            icon.center_y = SCREEN_HEIGHT - 60
            self.star_icons.append(icon)
            self.star_icon_sprites.append(icon)

        # ---------- ПОРТАЛ ----------
        self.portal_x = 134
        self.portal_y = 585
        self.portal_timer = 0
        self.at_portal = False
        self.fading = False
        self.level_ended = False
        self.level_result = None  # "win" или "lose"

        # ---------- ФИЗИЧЕСКИЙ ДВИЖОК ----------
        self.physics_engine = arcade.PhysicsEnginePlatformer(
            self.player,
            self.platforms,
            gravity_constant=GRAVITY
        )

        # ---------- СОСТОЯНИЕ ----------
        self.left_pressed = False
        self.right_pressed = False

        self.is_on_ground = True
        self.is_first_move = True
        self.facing_right = True

        self.walk_frame = 0
        self.jump_frame = 0
        self.walk_timer = 0
        self.jump_timer = 0

        # ---------- КАМЕРА ----------
        self.camera = arcade.Camera2D()
        self.game_timer = 0
        self.camera_zooming = False
        self.camera_zoomed = False
        self.current_zoom = 1.0

    # ---------- СМЕНА ТЕКСТУРЫ ----------
    def set_texture(self, texture):
        x = self.player.center_x
        bottom = self.player.bottom

        self.player.texture = texture
        self.player.center_x = x
        self.player.bottom = bottom

    # ---------- КООРДИНАТЫ МЫШКИ ----------
    def on_mouse_motion(self, x, y, dx, dy):
        self.set_caption(f"x={x}  y={y}")

    # ---------- ВВОД ----------
    def on_key_press(self, key, modifiers):
        # ---------- ОБРАБОТКА РЕЗУЛЬТАТА ----------
        if self.level_ended:
            if self.level_result == "win":
                if key == arcade.key.ENTER:
                    pass  # потом здесь переход на следующий уровень
            else:
                if key == arcade.key.R:
                    self.__init__()  # перезапуск уровня
                elif key == arcade.key.ESCAPE:
                    pass  # потом здесь переход в главное меню
            return

        if key == arcade.key.LEFT and self.camera_zoomed:
            self.left_pressed = True
            self.facing_right = False
            self.is_first_move = False

        elif key == arcade.key.RIGHT and self.camera_zoomed:
            self.right_pressed = True
            self.facing_right = True
            self.is_first_move = False

        elif key == arcade.key.SPACE:
            if self.is_on_ground and not self.fading and self.camera_zoomed:
                self.player.change_y = JUMP_SPEED
                self.is_on_ground = False
                self.jump_frame = 0
                self.jump_timer = 0
                self.is_first_move = False

    def on_key_release(self, key, modifiers):
        if key == arcade.key.LEFT:
            self.left_pressed = False
        elif key == arcade.key.RIGHT:
            self.right_pressed = False

    # ---------- ЛОГИКА ----------
    def on_update(self, delta_time):
        if self.level_ended:
            return

        self.game_timer += delta_time

        # ---------- КАМЕРА ----------
        if self.game_timer < CAMERA_ZOOM_DELAY:
            # показываем весь уровень
            self.current_zoom = 1.0
        elif not self.camera_zoomed:
            # приближаемся
            self.camera_zooming = True
            self.current_zoom += (CAMERA_TARGET_ZOOM - self.current_zoom) * CAMERA_ZOOM_SPEED
            if self.current_zoom >= CAMERA_TARGET_ZOOM - 0.01:
                self.current_zoom = CAMERA_TARGET_ZOOM
                self.camera_zoomed = True
                self.camera_zooming = False

        if self.camera_zoomed or self.camera_zooming:
            # камера следует за героем
            cam_x = self.player.center_x
            cam_y = self.player.center_y

            # размер видимой области
            view_w = SCREEN_WIDTH / self.current_zoom
            view_h = SCREEN_HEIGHT / self.current_zoom

            # ограничения чтобы камера не вылезала за уровень
            half_w = view_w / 2
            half_h = view_h / 2

            if cam_x < half_w:
                cam_x = half_w
            if cam_x > SCREEN_WIDTH - half_w:
                cam_x = SCREEN_WIDTH - half_w
            if cam_y < half_h:
                cam_y = half_h
            if cam_y > SCREEN_HEIGHT - half_h:
                cam_y = SCREEN_HEIGHT - half_h

            # плавное следование
            current_pos = self.camera.position
            new_x = current_pos[0] + (cam_x - current_pos[0]) * CAMERA_FOLLOW_SPEED
            new_y = current_pos[1] + (cam_y - current_pos[1]) * CAMERA_FOLLOW_SPEED

            self.camera.position = (new_x, new_y)
            self.camera.zoom = self.current_zoom
        else:
            self.camera.position = (SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
            self.camera.zoom = 1.0

        # движение по X
        if self.fading or not self.camera_zoomed:
            self.player.change_x = 0
        elif self.left_pressed and not self.right_pressed:
            self.player.change_x = -PLAYER_SPEED
            self.facing_right = False
        elif self.right_pressed and not self.left_pressed:
            self.player.change_x = PLAYER_SPEED
            self.facing_right = True
        else:
            self.player.change_x = 0

        # физический движок
        self.physics_engine.update()

        # можно ли прыгать
        self.is_on_ground = self.physics_engine.can_jump()

        # границы экрана
        if self.player.left < 0:
            self.player.left = 0
        if self.player.right > SCREEN_WIDTH:
            self.player.right = SCREEN_WIDTH

        # ---------- ЗВЁЗДЫ ----------
        self.bounce_timer += delta_time

        for star in self.stars:
            if not star.collected:
                star.sprite.center_y = star.base_y + math.sin(
                    self.bounce_timer * STAR_BOUNCE_SPEED) * STAR_BOUNCE_HEIGHT

                if arcade.check_for_collision(self.player, star.sprite):
                    star.collected = True
                    star.sprite.texture = self.yesstar_texture
                    star.sprite.scale = STAR_COLLECTED_SCALE
                    star.sprite.center_y = star.base_y
                    star.timer = 0

                    collected = sum(1 for s in self.stars if s.collected)
                    self.star_icon_sprites[collected - 1].texture = self.star_texture_icon
            else:
                star.timer += delta_time
                if star.timer >= 0.3:
                    star.sprite.visible = False

        # ---------- АНИМАЦИЯ ПЕРСОНАЖА ----------
        if not self.at_portal:
            if not self.is_on_ground:
                self.jump_timer += delta_time
                if self.jump_timer >= ANIMATION_SPEED:
                    self.jump_timer = 0
                    if self.jump_frame < 4:
                        self.jump_frame += 1

                texture = self.jump[self.jump_frame][0 if self.facing_right else 1]
                self.set_texture(texture)

            elif self.player.change_x != 0:
                self.walk_timer += delta_time
                if self.walk_timer >= ANIMATION_SPEED:
                    self.walk_timer = 0
                    self.walk_frame = (self.walk_frame + 1) % 6

                texture = self.walk[self.walk_frame][0 if self.facing_right else 1]
                self.set_texture(texture)

            else:
                self.walk_frame = 0
                self.walk_timer = 0

                if self.is_first_move:
                    texture = self.stay_start[0 if self.facing_right else 1]
                else:
                    texture = self.stay_idle[0 if self.facing_right else 1]

                self.set_texture(texture)

        # ---------- ПОРТАЛ ----------
        if not self.level_ended:
            dist = math.sqrt((self.player.center_x - self.portal_x) ** 2 +
                             (self.player.center_y - self.portal_y) ** 2)

            if dist < 40:
                if not self.at_portal:
                    self.at_portal = True
                    self.portal_timer = 0

                self.portal_timer += delta_time

                if self.portal_timer > 0:
                    texture = self.stay_start[0 if self.facing_right else 1]
                    self.set_texture(texture)

                if self.portal_timer >= 1.0:
                    self.fading = True

                if self.fading:
                    current_alpha = self.player.alpha
                    current_alpha -= 5
                    if current_alpha <= 0:
                        current_alpha = 0
                        self.level_ended = True

                        collected = sum(1 for s in self.stars if s.collected)
                        if collected >= len(self.stars):
                            self.level_result = "win"
                        else:
                            self.level_result = "lose"

                    self.player.alpha = current_alpha
            else:
                self.at_portal = False
                self.portal_timer = 0
                self.fading = False
                self.player.alpha = 255

    def on_draw(self):
        self.clear()

        # игровая камера
        self.camera.use()

        self.background_list.draw()
        self.platforms.draw()
        self.star_list.draw()
        self.player_list.draw()

        # UI без камеры
        arcade.Camera2D().use()

        self.star_icons.draw()

        # ---------- ЭКРАН РЕЗУЛЬТАТА ----------
        if self.level_ended:
            arcade.draw_lbwh_rectangle_filled(
                0, 0, SCREEN_WIDTH, SCREEN_HEIGHT,
                (0, 0, 0, 150)
            )

            if self.level_result == "win":
                arcade.draw_text(
                    "Уровень пройден!",
                    SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 50,
                    arcade.color.YELLOW,
                    font_size=40,
                    bold=True,
                    anchor_x="center"
                )
                arcade.draw_text(
                    "Нажмите ENTER для продолжения",
                    SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 30,
                    arcade.color.WHITE,
                    font_size=20,
                    anchor_x="center"
                )
            else:
                arcade.draw_text(
                    "Собраны не все звёзды!",
                    SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 50,
                    arcade.color.RED,
                    font_size=40,
                    bold=True,
                    anchor_x="center"
                )
                arcade.draw_text(
                    "R — заново    ESC — главное меню",
                    SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 30,
                    arcade.color.WHITE,
                    font_size=20,
                    anchor_x="center"
                )

def main():
    GameWindow()
    arcade.run()


if __name__ == "__main__":
    main()