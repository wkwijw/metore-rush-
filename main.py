
import random
from kivy.app import App
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle, Ellipse, Triangle, Line
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.core.window import Window
from kivy.utils import get_color_from_hex


class MeteorRush(Widget):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.state = "menu"
        self.score = 0
        self.high_score = 0
        self.meteors = []
        self.stars = []
        self.player_x = 0
        self.player_y = 110
        self.spawn_timer = 0
        self.elapsed = 0

        with self.canvas:
            Color(*get_color_from_hex("#070B20"))
            self.background = Rectangle(pos=self.pos, size=self.size)

        self.star_group = []
        with self.canvas:
            for i in range(65):
                Color(0.6, 0.75, 1, random.uniform(0.3, 1))
                star = Ellipse(
                    pos=(random.randint(0, 400), random.randint(0, 800)),
                    size=(random.choice([2, 3, 4]),) * 2
                )
                self.star_group.append(star)

        with self.canvas:
            Color(0.1, 0.85, 1)
            self.ship = Triangle(points=[0, 0, 0, 0, 0, 0])

            Color(0.1, 0.5, 1, 0.7)
            self.engine = Triangle(points=[0, 0, 0, 0, 0, 0])

        self.score_label = Label(
            text="SCORE: 0",
            font_size="20sp",
            pos_hint={"center_x": 0.5, "top": 0.98}
        )
        self.add_widget(self.score_label)

        self.high_label = Label(
            text="BEST: 0",
            font_size="14sp",
            pos_hint={"x": 0.03, "top": 0.98}
        )
        self.add_widget(self.high_label)

        self.title = Label(
            text="[b]METEOR RUSH[/b]\n[color=00D9FF]SPACE SURVIVAL[/color]",
            markup=True,
            font_size="32sp",
            halign="center",
            pos_hint={"center_x": 0.5, "center_y": 0.68},
            size_hint=(1, 0.2)
        )
        self.add_widget(self.title)

        self.description = Label(
            text="Avoid meteors. Survive as long as possible!",
            font_size="14sp",
            pos_hint={"center_x": 0.5, "center_y": 0.53},
            size_hint=(0.9, 0.1)
        )
        self.add_widget(self.description)

        self.play_button = Button(
            text="START GAME",
            size_hint=(0.65, None),
            height=55,
            pos_hint={"center_x": 0.5, "center_y": 0.38},
            background_normal="",
            background_color=(0.0, 0.65, 0.95, 1),
            color=(1, 1, 1, 1),
            bold=True
        )
        self.play_button.bind(on_press=self.start_game)
        self.add_widget(self.play_button)

        self.game_over_label = Label(
            text="",
            markup=True,
            font_size="27sp",
            halign="center",
            pos_hint={"center_x": 0.5, "center_y": 0.58},
            size_hint=(1, 0.25)
        )
        self.add_widget(self.game_over_label)

        self.restart_button = Button(
            text="PLAY AGAIN",
            size_hint=(0.65, None),
            height=55,
            pos_hint={"center_x": 0.5, "center_y": 0.35},
            background_normal="",
            background_color=(0.0, 0.65, 0.95, 1)
        )
        self.restart_button.bind(on_press=self.start_game)
        self.add_widget(self.restart_button)

        self.hide_game_ui()
        self.show_menu()

        Clock.schedule_interval(self.update, 1 / 60)

    def hide_game_ui(self):
        self.title.opacity = 0
        self.description.opacity = 0
        self.play_button.opacity = 0
        self.play_button.disabled = True
        self.game_over_label.opacity = 0
        self.restart_button.opacity = 0
        self.restart_button.disabled = True
        self.score_label.opacity = 0
        self.high_label.opacity = 0

    def show_menu(self):
        self.hide_game_ui()
        self.title.opacity = 1
        self.description.opacity = 1
        self.play_button.opacity = 1
        self.play_button.disabled = False

    def start_game(self, *args):
        self.clear_meteors()

        self.state = "playing"
        self.score = 0
        self.elapsed = 0
        self.spawn_timer = 0

        self.player_x = self.width / 2
        self.player_y = self.height * 0.16

        self.hide_game_ui()
        self.score_label.opacity = 1
        self.high_label.opacity = 1

        self.draw_ship()

    def draw_ship(self):
        x = self.player_x
        y = self.player_y

        self.ship.points = [
            x, y + 27,
            x - 23, y - 20,
            x + 23, y - 20
        ]

        self.engine.points = [
            x - 9, y - 17,
            x + 9, y - 17,
            x, y - 34
        ]

    def spawn_meteor(self):
        size = random.randint(27, 45)
        x = random.randint(10, max(11, int(self.width - size - 10)))
        y = self.height + size

        speed = random.randint(230, 350) + self.elapsed * 4

        with self.canvas:
            Color(1, 0.25, 0.12, 1)
            body = Ellipse(pos=(x, y), size=(size, size))

            Color(1, 0.65, 0.25, 1)
            detail = Ellipse(
                pos=(x + size * 0.2, y + size * 0.2),
                size=(size * 0.25, size * 0.25)
            )

        self.meteors.append({
            "body": body,
            "detail": detail,
            "x": x,
            "y": y,
            "size": size,
            "speed": speed
        })

    def clear_meteors(self):
        for meteor in self.meteors:
            self.canvas.remove(meteor["body"])
            self.canvas.remove(meteor["detail"])

        self.meteors.clear()

    def on_touch_down(self, touch):
        if self.state == "playing":
            self.move_player(touch.x)
            return True
        return super().on_touch_down(touch)

    def on_touch_move(self, touch):
        if self.state == "playing":
            self.move_player(touch.x)
            return True
        return super().on_touch_move(touch)

    def move_player(self, x):
        self.player_x = max(25, min(self.width - 25, x))
        self.draw_ship()

    def end_game(self):
        self.state = "gameover"
        self.high_score = max(self.high_score, self.score)

        self.game_over_label.text = (
            "[b][color=FF4545]GAME OVER[/color][/b]\n\n"
            f"SCORE: {self.score}\n"
            f"BEST: {self.high_score}"
        )

        self.game_over_label.opacity = 1
        self.restart_button.opacity = 1
        self.restart_button.disabled = False

    def update(self, dt):
        if self.width <= 0 or self.height <= 0:
            return

        for star in self.star_group:
            x, y = star.pos
            y -= 35 * dt

            if y < 0:
                y = self.height

            star.pos = (x, y)

        if self.state != "playing":
            return

        self.elapsed += dt
        self.spawn_timer += dt
        self.score = int(self.elapsed * 10)

        self.score_label.text = f"SCORE: {self.score}"
        self.high_label.text = f"BEST: {max(self.high_score, self.score)}"

        spawn_rate = max(0.3, 0.85 - self.elapsed * 0.008)

        if self.spawn_timer >= spawn_rate:
            self.spawn_meteor()
            self.spawn_timer = 0

        for meteor in self.meteors[:]:
            meteor["y"] -= meteor["speed"] * dt

            x = meteor["x"]
            y = meteor["y"]
            size = meteor["size"]

            meteor["body"].pos = (x, y)
            meteor["detail"].pos = (
                x + size * 0.2,
                y + size * 0.2
            )

            dx = abs(self.player_x - (x + size / 2))
            dy = abs(self.player_y - (y + size / 2))

            if dx < size / 2 + 15 and dy < size / 2 + 17:
                self.end_game()
                return

            if y < -size:
                self.canvas.remove(meteor["body"])
                self.canvas.remove(meteor["detail"])
                self.meteors.remove(meteor)


class MeteorRushApp(App):

    def build(self):
        self.title = "Meteor Rush"
        return MeteorRush()


if __name__ == "__main__":
    MeteorRushApp().run()
