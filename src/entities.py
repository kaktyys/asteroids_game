import math
from typing import Tuple
from src.config import (
    EXPLOSION_TOTAL_FRAMES,
    MISSILE_LIFESPAN,
    MISSILE_RADIUS,
    MISSILE_SPEED,
    SHIP_FRICTION,
    SHIP_RADIUS,
    SHIP_ROTATION_SPEED,
    SHIP_THRUST_ACCEL,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)

Vector2D = Tuple[float, float]


def angle_to_vector(angle_deg: float) -> Vector2D:
    rad = math.radians(angle_deg)
    return math.cos(rad), -math.sin(rad)


def distance(pos1: Vector2D, pos2: Vector2D) -> float:
    return math.hypot(pos1[0] - pos2[0], pos1[1] - pos2[1])


class SpaceObject:

    def __init__(
            self,
            pos: Vector2D,
            vel: Vector2D,
            angle: float,
            angle_vel: float,
            radius: float,
    ) -> None:
        self.pos: Vector2D = pos
        self.vel: Vector2D = vel
        self.angle: float = angle
        self.angle_vel: float = angle_vel
        self.radius: float = radius

    def update(self) -> None:
        new_x = (self.pos[0] + self.vel[0]) % WINDOW_WIDTH
        new_y = (self.pos[1] + self.vel[1]) % WINDOW_HEIGHT
        self.pos = (new_x, new_y)
        self.angle = (self.angle + self.angle_vel) % 360

    def collides_with(self, other: "SpaceObject") -> bool:
        return distance(self.pos, other.pos) < (self.radius + other.radius)


class Missile(SpaceObject):

    def __init__(self, pos: Vector2D, vel: Vector2D, angle: float) -> None:
        super().__init__(pos=pos, vel=vel, angle=angle, angle_vel=0.0, radius=MISSILE_RADIUS)
        self.age: int = 0

    def update(self) -> None:
        super().update()
        self.age += 1

    @property
    def is_expired(self) -> bool:
        return self.age >= MISSILE_LIFESPAN


class Asteroid(SpaceObject):

    def __init__(self, pos: Vector2D, vel: Vector2D, angle: float, angle_vel: float, radius: float) -> None:
        super().__init__(pos=pos, vel=vel, angle=angle, angle_vel=angle_vel, radius=radius)


class Ship(SpaceObject):

    def __init__(self, pos: Vector2D) -> None:
        super().__init__(pos=pos, vel=(0.0, 0.0), angle=0.0, angle_vel=0.0, radius=SHIP_RADIUS)
        self.thrust: bool = False

    def reset(self, pos: Vector2D) -> None:
        self.pos = pos
        self.vel = (0.0, 0.0)
        self.angle = 0.0
        self.angle_vel = 0.0
        self.thrust = False

    def rotate_left(self) -> None:
        self.angle_vel = SHIP_ROTATION_SPEED

    def rotate_right(self) -> None:
        self.angle_vel = -SHIP_ROTATION_SPEED

    def stop_rotation(self) -> None:
        self.angle_vel = 0.0

    def set_thrust(self, active: bool) -> None:
        self.thrust = active

    def update(self) -> None:
        if self.thrust:
            fx, fy = angle_to_vector(self.angle)
            self.vel = (
                self.vel[0] + fx * SHIP_THRUST_ACCEL,
                self.vel[1] + fy * SHIP_THRUST_ACCEL,
            )

        vx = self.vel[0] * SHIP_FRICTION
        vy = self.vel[1] * SHIP_FRICTION
        if math.hypot(vx, vy) < 0.02 and not self.thrust:
            vx, vy = 0.0, 0.0
        self.vel = (vx, vy)

        super().update()

    def shoot(self) -> Missile:
        fx, fy = angle_to_vector(self.angle)
        nose_pos = (
            (self.pos[0] + fx * self.radius) % WINDOW_WIDTH,
            (self.pos[1] + fy * self.radius) % WINDOW_HEIGHT,
        )
        missile_vel = (fx * MISSILE_SPEED, fy * MISSILE_SPEED)
        return Missile(pos=nose_pos, vel=missile_vel, angle=self.angle)


class Explosion:

    def __init__(self, pos: Vector2D) -> None:
        self.pos: Vector2D = pos
        self.frame_index: int = 0

    def update(self) -> None:
        self.frame_index += 1

    @property
    def is_finished(self) -> bool:
        return self.frame_index >= EXPLOSION_TOTAL_FRAMES
