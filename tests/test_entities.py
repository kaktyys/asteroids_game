import unittest
from src.config import MISSILE_LIFESPAN, WINDOW_HEIGHT, WINDOW_WIDTH
from src.entities import Asteroid, Ship


class TestAsteroidsEntities(unittest.TestCase):

    def test_toroidal_screen_wrap(self) -> None:
        ship = Ship((WINDOW_WIDTH - 2, WINDOW_HEIGHT / 2))
        ship.vel = (10.0, 0.0)
        ship.update()
        self.assertLess(ship.pos[0], 20.0)

    def test_missile_expires_after_lifespan(self) -> None:
        ship = Ship((100.0, 100.0))
        missile = ship.shoot()
        for _ in range(MISSILE_LIFESPAN):
            self.assertFalse(missile.is_expired)
            missile.update()
        self.assertTrue(missile.is_expired)

    def test_ship_asteroid_collision(self) -> None:
        ship = Ship((200.0, 200.0))
        asteroid = Asteroid((210.0, 200.0), (0.0, 0.0), 0.0, 0.0, 30.0)
        self.assertTrue(ship.collides_with(asteroid))


if __name__ == "__main__":
    unittest.main()
