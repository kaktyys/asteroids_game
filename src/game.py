import random
import tkinter as tk
from typing import List, Set
from src.config import (
    ASTEROID_MAX_ANGULAR_VEL,
    ASTEROID_MAX_SPEED,
    ASTEROID_MIN_SPEED,
    ASTEROID_RADIUS,
    ASTEROID_SPAWN_INTERVAL_MS,
    FRAME_DELAY_MS,
    INITIAL_LIVES,
    INITIAL_SCORE,
    MAX_ASTEROIDS,
    SPLASH_HEIGHT,
    SPLASH_WIDTH,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from src.entities import Asteroid, Explosion, Missile, Ship, distance
from src.sprites import SpriteManager


class AsteroidsGame:

    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Asteroids")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(
            self.root,
            width=WINDOW_WIDTH,
            height=WINDOW_HEIGHT,
            highlightthickness=0,
        )
        self.canvas.pack()

        self.sprites = SpriteManager()
        self.ship = Ship((WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2))
        self.asteroids: List[Asteroid] = []
        self.missiles: List[Missile] = []
        self.explosions: List[Explosion] = []

        self.lives: int = INITIAL_LIVES
        self.score: int = INITIAL_SCORE
        self.in_play: bool = False
        self.debris_offset_x: float = 0.0
        self.pressed_keys: Set[str] = set()

        self._frame_images: List[tk.PhotoImage] = []

        self.root.bind("<KeyPress>", self._on_key_down)
        self.root.bind("<KeyRelease>", self._on_key_up)
        self.canvas.bind("<Button-1>", self._on_mouse_click)

    def _on_mouse_click(self, event: tk.Event) -> None:
        if self.in_play:
            return

        cx, cy = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
        left = cx - SPLASH_WIDTH // 2
        right = cx + SPLASH_WIDTH // 2
        top = cy - SPLASH_HEIGHT // 2
        bottom = cy + SPLASH_HEIGHT // 2

        if left <= event.x <= right and top <= event.y <= bottom:
            self._start_new_game()

    def _start_new_game(self) -> None:
        self.lives = INITIAL_LIVES
        self.score = INITIAL_SCORE
        self.asteroids.clear()
        self.missiles.clear()
        self.explosions.clear()
        self.ship.reset((WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2))
        self.in_play = True

    def _on_key_down(self, event: tk.Event) -> None:
        if not self.in_play:
            return

        key = event.keysym
        if key == "Left":
            self.ship.rotate_left()
        elif key == "Right":
            self.ship.rotate_right()
        elif key == "Up":
            self.ship.set_thrust(True)
        elif key == "space" and "space" not in self.pressed_keys:
            self.missiles.append(self.ship.shoot())

        self.pressed_keys.add(key)

    def _on_key_up(self, event: tk.Event) -> None:
        key = event.keysym
        self.pressed_keys.discard(key)

        if key in ("Left", "Right"):
            if "Left" in self.pressed_keys:
                self.ship.rotate_left()
            elif "Right" in self.pressed_keys:
                self.ship.rotate_right()
            else:
                self.ship.stop_rotation()
        elif key == "Up":
            self.ship.set_thrust(False)

    def _spawn_asteroid_timer(self) -> None:
        if self.in_play and len(self.asteroids) < MAX_ASTEROIDS:
            for _ in range(10):
                pos = (random.uniform(0, WINDOW_WIDTH), random.uniform(0, WINDOW_HEIGHT))
                if distance(pos, self.ship.pos) > (ASTEROID_RADIUS + self.ship.radius) * 2.2:
                    vel = (
                        random.choice([-1, 1]) * random.uniform(ASTEROID_MIN_SPEED, ASTEROID_MAX_SPEED),
                        random.choice([-1, 1]) * random.uniform(ASTEROID_MIN_SPEED, ASTEROID_MAX_SPEED),
                    )
                    angle = random.uniform(0, 360)
                    angle_vel = random.uniform(-ASTEROID_MAX_ANGULAR_VEL, ASTEROID_MAX_ANGULAR_VEL)
                    self.asteroids.append(Asteroid(pos, vel, angle, angle_vel, ASTEROID_RADIUS))
                    break

        self.root.after(ASTEROID_SPAWN_INTERVAL_MS, self._spawn_asteroid_timer)

    def _update_physics(self) -> None:
        self.debris_offset_x = (self.debris_offset_x - 0.8) % WINDOW_WIDTH

        if not self.in_play:
            return

        self.ship.update()

        for asteroid in self.asteroids:
            asteroid.update()

        for missile in self.missiles:
            missile.update()
        self.missiles = [m for m in self.missiles if not m.is_expired]

        for explosion in self.explosions:
            explosion.update()
        self.explosions = [e for e in self.explosions if not e.is_finished]

        remaining_asteroids: List[Asteroid] = []
        for asteroid in self.asteroids:
            hit_missile = None
            for missile in self.missiles:
                if asteroid.collides_with(missile):
                    hit_missile = missile
                    break

            if hit_missile is not None:
                self.missiles.remove(hit_missile)
                self.explosions.append(Explosion(asteroid.pos))
                self.score += 1
            else:
                remaining_asteroids.append(asteroid)
        self.asteroids = remaining_asteroids

        for asteroid in list(self.asteroids):
            if self.ship.collides_with(asteroid):
                self.asteroids.remove(asteroid)
                self.explosions.append(Explosion(asteroid.pos))
                self.lives -= 1
                self.ship.reset((WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2))

                if self.lives <= 0:
                    self.lives = 0
                    self.in_play = False
                    self.asteroids.clear()
                    self.missiles.clear()
                    self.explosions.clear()
                break

    def _render(self) -> None:
        self.canvas.delete("all")
        self._frame_images.clear()

        self.canvas.create_image(0, 0, image=self.sprites.bg_static, anchor="nw")

        self.canvas.create_image(self.debris_offset_x, 0, image=self.sprites.bg_debris, anchor="nw")
        self.canvas.create_image(
            self.debris_offset_x - WINDOW_WIDTH, 0, image=self.sprites.bg_debris, anchor="nw"
        )

        if self.in_play:
            for missile in self.missiles:
                self.canvas.create_image(
                    missile.pos[0], missile.pos[1], image=self.sprites.missile_image
                )

            ship_pil = self.sprites.ship_thrust_pil if self.ship.thrust else self.sprites.ship_idle_pil
            ship_tk = self.sprites.rotate_pil_to_tk(ship_pil, self.ship.angle)
            self._frame_images.append(ship_tk)
            self.canvas.create_image(self.ship.pos[0], self.ship.pos[1], image=ship_tk)

            for asteroid in self.asteroids:
                ast_tk = self.sprites.rotate_pil_to_tk(self.sprites.asteroid_pil, asteroid.angle)
                self._frame_images.append(ast_tk)
                self.canvas.create_image(asteroid.pos[0], asteroid.pos[1], image=ast_tk)

            for explosion in self.explosions:
                tile = self.sprites.explosion_frames[explosion.frame_index]
                self.canvas.create_image(explosion.pos[0], explosion.pos[1], image=tile)
        else:
            self.canvas.create_image(
                WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2, image=self.sprites.splash_image
            )

        self.canvas.create_text(
            90, 30, text=f"Lives: {self.lives}", fill="#00FF00", font=("Arial", 22, "bold")
        )
        self.canvas.create_text(
            WINDOW_WIDTH - 100, 30, text=f"Score: {self.score}", fill="#00FF00", font=("Arial", 22, "bold")
        )

    def _game_loop(self) -> None:
        self._update_physics()
        self._render()
        self.root.after(FRAME_DELAY_MS, self._game_loop)

    def run(self) -> None:
        self._spawn_asteroid_timer()
        self._game_loop()
        self.root.mainloop()
