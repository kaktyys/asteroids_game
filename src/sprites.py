import math
import random
from typing import List, Tuple
from PIL import Image, ImageDraw, ImageFont, ImageTk
from src.config import (
    ASTEROID_RADIUS,
    EXPLOSION_COLS,
    EXPLOSION_ROWS,
    EXPLOSION_TILE_SIZE,
    SPLASH_HEIGHT,
    SPLASH_WIDTH,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)

class SpriteManager:

    def __init__(self) -> None:
        self.bg_static = ImageTk.PhotoImage(self._create_nebula_background())
        self.bg_debris = ImageTk.PhotoImage(self._create_debris_layer())
        self.splash_image = ImageTk.PhotoImage(self._create_splash_screen())

        self.ship_idle_pil = self._create_ship_image(thrust=False)
        self.ship_thrust_pil = self._create_ship_image(thrust=True)
        self.asteroid_pil = self._create_asteroid_image()
        self.missile_image = ImageTk.PhotoImage(self._create_missile_image())

        explosion_sheet = self._create_explosion_tilesheet()
        self.explosion_frames: List[ImageTk.PhotoImage] = self._slice_tilesheet(
            explosion_sheet, EXPLOSION_COLS, EXPLOSION_ROWS, EXPLOSION_TILE_SIZE
        )

    @staticmethod
    def rotate_pil_to_tk(pil_image: Image.Image, angle_deg: float) -> ImageTk.PhotoImage:
        rotated = pil_image.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
        return ImageTk.PhotoImage(rotated)

    @staticmethod
    def _create_nebula_background() -> Image.Image:
        img = Image.new("RGBA", (WINDOW_WIDTH, WINDOW_HEIGHT), (12, 10, 24, 255))
        draw = ImageDraw.Draw(img)
        rng = random.Random(42)

        nebula_colors = [(75, 25, 45, 50), (25, 45, 85, 50), (95, 45, 20, 45)]
        for _ in range(35):
            cx = rng.randint(0, WINDOW_WIDTH)
            cy = rng.randint(0, WINDOW_HEIGHT)
            r = rng.randint(60, 170)
            color = rng.choice(nebula_colors)
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)

        for _ in range(180):
            sx = rng.randint(0, WINDOW_WIDTH)
            sy = rng.randint(0, WINDOW_HEIGHT)
            size = rng.choice([1, 1, 2])
            star_color = rng.choice([(255, 255, 255, 220), (180, 210, 255, 200), (255, 190, 210, 200)])
            draw.ellipse((sx - size, sy - size, sx + size, sy + size), fill=star_color)

        return img

    @staticmethod
    def _create_debris_layer() -> Image.Image:
        img = Image.new("RGBA", (WINDOW_WIDTH, WINDOW_HEIGHT), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        rng = random.Random(108)

        for _ in range(45):
            cx = rng.randint(15, WINDOW_WIDTH - 15)
            cy = rng.randint(15, WINDOW_HEIGHT - 15)
            rx = rng.randint(4, 12)
            ry = rng.randint(3, 9)
            draw.ellipse(
                (cx - rx, cy - ry, cx + rx, cy + ry),
                fill=(130, 125, 120, 115),
                outline=(80, 75, 70, 140),
            )
        return img

    @staticmethod
    def _create_splash_screen() -> Image.Image:
        img = Image.new("RGBA", (SPLASH_WIDTH, SPLASH_HEIGHT), (35, 30, 85, 195))
        draw = ImageDraw.Draw(img)
        draw.rectangle((0, 0, SPLASH_WIDTH - 1, SPLASH_HEIGHT - 1), outline=(70, 110, 230, 255), width=3)

        font_large = ImageFont.load_default(size=42)
        font_small = ImageFont.load_default(size=20)

        draw.text((SPLASH_WIDTH // 2, 105), "RiceRocks", fill=(235, 240, 255, 255), font=font_large, anchor="mm")
        draw.text((SPLASH_WIDTH // 2, 185), "CLICK TO START", fill=(255, 255, 255, 255), font=font_small, anchor="mm")
        return img

    @staticmethod
    def _create_ship_image(thrust: bool) -> Image.Image:
        size = 72
        c = size // 2
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        if thrust:
            draw.polygon([(c - 16, c - 8), (c - 34, c), (c - 16, c + 8)], fill=(255, 120, 20, 240))
            draw.polygon([(c - 16, c - 4), (c - 26, c), (c - 16, c + 4)], fill=(255, 240, 120, 255))

        hull = [(c + 26, c), (c - 16, c - 20), (c - 10, c), (c - 16, c + 20)]
        draw.polygon(hull, fill=(215, 225, 235, 255), outline=(60, 70, 90, 255))
        draw.polygon([(c + 12, c), (c - 8, c - 10), (c - 8, c + 10)], fill=(195, 45, 55, 255))
        draw.ellipse((c - 2, c - 4, c + 10, c + 4), fill=(80, 190, 255, 255))
        return img

    @staticmethod
    def _create_asteroid_image() -> Image.Image:
        size = int(ASTEROID_RADIUS * 2.2)
        c = size // 2
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        rng = random.Random(7)

        points: List[Tuple[float, float]] = []
        steps = 16
        for i in range(steps):
            angle = (2 * math.pi * i) / steps
            r = ASTEROID_RADIUS * rng.uniform(0.86, 1.02)
            points.append((c + r * math.cos(angle), c + r * math.sin(angle)))

        draw.polygon(points, fill=(135, 135, 140, 255), outline=(75, 75, 80, 255))
        craters = [(-10, -8, 8), (11, -5, 6), (-4, 12, 7), (8, 10, 5)]
        for dx, dy, cr in craters:
            draw.ellipse((c + dx - cr, c + dy - cr, c + dx + cr, c + dy + cr), fill=(95, 95, 102, 255))
        return img

    @staticmethod
    def _create_missile_image() -> Image.Image:
        img = Image.new("RGBA", (12, 12), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.ellipse((1, 1, 10, 10), fill=(255, 90, 40, 200))
        draw.ellipse((3, 3, 8, 8), fill=(255, 250, 180, 255))
        return img

    @staticmethod
    def _create_explosion_tilesheet() -> Image.Image:
        width = EXPLOSION_COLS * EXPLOSION_TILE_SIZE
        height = EXPLOSION_ROWS * EXPLOSION_TILE_SIZE
        sheet = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(sheet)

        total = EXPLOSION_COLS * EXPLOSION_ROWS
        for idx in range(total):
            col = idx % EXPLOSION_COLS
            row = idx // EXPLOSION_COLS
            cx = col * EXPLOSION_TILE_SIZE + EXPLOSION_TILE_SIZE // 2
            cy = row * EXPLOSION_TILE_SIZE + EXPLOSION_TILE_SIZE // 2

            progress = idx / (total - 1)
            max_r = int((EXPLOSION_TILE_SIZE * 0.45) * math.sin(progress * math.pi * 0.85 + 0.2))
            alpha = int(255 * (1.0 - progress * 0.85))

            if max_r > 2:
                draw.ellipse(
                    (cx - max_r, cy - max_r, cx + max_r, cy + max_r),
                    fill=(255, 110, 20, alpha),
                )
                inner_r = int(max_r * 0.65)
                draw.ellipse(
                    (cx - inner_r, cy - inner_r, cx + inner_r, cy + inner_r),
                    fill=(255, 235, 120, alpha),
                )
        return sheet

    @staticmethod
    def _slice_tilesheet(
        sheet: Image.Image, cols: int, rows: int, tile_size: int
    ) -> List[ImageTk.PhotoImage]:
        frames: List[ImageTk.PhotoImage] = []
        for row in range(rows):
            for col in range(cols):
                box = (col * tile_size, row * tile_size, (col + 1) * tile_size, (row + 1) * tile_size)
                tile = sheet.crop(box)
                frames.append(ImageTk.PhotoImage(tile))
        return frames
