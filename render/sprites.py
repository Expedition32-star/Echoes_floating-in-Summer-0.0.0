import pygame
import os
import config

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")

class SpriteManager:
    def __init__(self):
        self.cell_size = config.CELL_SIZE
        self.sprites = {}
        self._load_all()

    def _load(self, name):
        path = os.path.join(ASSETS_DIR, f"{name}.png")
        img = pygame.image.load(path).convert_alpha()
        return pygame.transform.smoothscale(img, (self.cell_size,self.cell_size))

    def _load_all(self):
        for key in ["floor", "player", "enemy", "weapon", "exit", "echo"]:
            self.sprites[key] = self._load(key)

    def get(self, name):
        return self.sprites[name]
