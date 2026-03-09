import pygame
import os

class Player:
    def __init__(self, color, base_speed, jump_power, image_path=None):
        self.WIDTH, self.HEIGHT = 1280, 720
        self.rect = pygame.Rect(100, self.HEIGHT - 120, 40, 60)
        self.color = color
        self.vel_y = 0
        self.on_ground = False
        self.base_speed = base_speed
        self.speed = self.base_speed
        self.jump_power = jump_power
        self.gravity = 0.8
        self.jump_count = 0
        self.max_jumps = 2
        self.distance = 0
        self.max_speed = 15
        
        # 加载图片
        self.image = None
        if image_path and os.path.exists(image_path):
            self.image = pygame.image.load(image_path).convert_alpha()
            self.image = pygame.transform.scale(self.image, (self.rect.width, self.rect.height))

    def update(self, tiles):
        speed_multiplier = 1 + (self.distance / 15000)
        self.speed = min(self.max_speed, self.base_speed * speed_multiplier)
        current_jump_power = self.jump_power * (1 + (self.speed - self.base_speed) / 40)
        current_gravity = self.gravity * (1 + (self.speed - self.base_speed) / 40)
        
        self.vel_y += current_gravity
        self.rect.y += self.vel_y
        self.on_ground = False

        for tile in tiles:
            if self.rect.colliderect(tile):
                if self.vel_y > 0:
                    self.rect.bottom = tile.top
                    self.vel_y = 0
                    self.on_ground = True
                    self.jump_count = 0
                elif self.vel_y < 0:
                    self.rect.top = tile.bottom
                    self.vel_y = 0

        self.rect.x += self.speed
        self.distance = max(self.distance, self.rect.x - 100)
        
        for tile in tiles:
            if self.rect.colliderect(tile):
                if self.speed > 0: self.rect.right = tile.left
                elif self.speed < 0: self.rect.left = tile.right

        if self.rect.top > self.HEIGHT:
            return True
        return False

    def jump(self):
        if self.jump_count < self.max_jumps:
            dynamic_jump_power = self.jump_power * (1 + (self.speed - self.base_speed) / 40)
            self.vel_y = dynamic_jump_power
            self.jump_count += 1
            self.on_ground = False

    def draw(self, surface, camera_x):
        draw_rect = self.rect.copy()
        draw_rect.x -= camera_x
        
        if self.image:
            surface.blit(self.image, draw_rect)
        else:
            pygame.draw.rect(surface, self.color, draw_rect)
            eye_y = draw_rect.y + 15
            pygame.draw.circle(surface, (0, 0, 0), (draw_rect.x + 12, eye_y), 4)
            pygame.draw.circle(surface, (0, 0, 0), (draw_rect.x + 28, eye_y), 4)
            pygame.draw.line(surface, (0, 0, 0), (draw_rect.x + 8, eye_y - 8), (draw_rect.x + 16, eye_y - 5), 2)
            pygame.draw.line(surface, (0, 0, 0), (draw_rect.x + 32, eye_y - 8), (draw_rect.x + 24, eye_y - 5), 2)
            pygame.draw.arc(surface, (0, 0, 0), (draw_rect.x + 10, draw_rect.y + 25, 20, 15), 3.14, 0, 2)

class BalancedPlayer(Player):
    def __init__(self):
        super().__init__((255, 200, 0), base_speed=10, jump_power=-15, image_path='assets/images/char_balanced.png')

class SpeedyPlayer(Player):
    def __init__(self):
        super().__init__((0, 200, 255), base_speed=13, jump_power=-13, image_path='assets/images/char_speedy.png')

class HighJumpPlayer(Player):
    def __init__(self):
        super().__init__((200, 255, 0), base_speed=6, jump_power=-17, image_path='assets/images/char_highjump.png')
