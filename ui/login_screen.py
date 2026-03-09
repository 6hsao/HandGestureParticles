import pygame
from ui.base_screen import BaseScreen

class LoginScreen(BaseScreen):
    def __init__(self, screen, manager):
        super().__init__(screen, manager)
        self.buttons = {
            "开始游戏": pygame.Rect(self.width // 2 - 100, 250, 200, 50),
            "角色选择": pygame.Rect(self.width // 2 - 100, 320, 200, 50),
            "关卡选择": pygame.Rect(self.width // 2 - 100, 390, 200, 50),
            "排行榜":   pygame.Rect(self.width // 2 - 100, 460, 200, 50)
        }
        self.hovered_btn = None

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered_btn = None
            for name, rect in self.buttons.items():
                if rect.collidepoint(event.pos):
                    self.hovered_btn = name
                    break
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1: # 左键
                for name, rect in self.buttons.items():
                    if rect.collidepoint(event.pos):
                        self.handle_click(name)

    def handle_click(self, name):
        if name == "开始游戏":
            self.manager.current_screen = "game"
        elif name == "角色选择":
            self.manager.current_screen = "character"
        elif name == "关卡选择":
            self.manager.current_screen = "map"
        elif name == "排行榜":
            self.manager.current_screen = "leaderboard"

    def draw(self):
        # 1. 绘制科幻背景
        self.draw_sci_fi_bg()
        
        # 2. 绘制全息面板标题
        title_text = "Hand Gesture Particles"
        # 标题阴影/发光
        title_glow = self.title_font.render(title_text, True, (0, 100, 255))
        title_surf = self.title_font.render(title_text, True, (255, 255, 255))
        title_rect = title_surf.get_rect(center=(self.width // 2, 120))
        
        # 动态标题偏移
        import math
        import time
        offset_y = math.sin(time.time() * 2) * 5
        self.screen.blit(title_glow, title_rect.move(2, 2 + offset_y))
        self.screen.blit(title_surf, title_rect.move(0, offset_y))
        
        # 3. 绘制装饰性电路图 (在按钮后面)
        pygame.draw.circle(self.screen, (0, 100, 255), (self.width // 2, 400), 250, 1)
        pygame.draw.circle(self.screen, (100, 0, 255), (self.width // 2, 400), 280, 1)
        
        # 4. 绘制按钮
        for name, rect in self.buttons.items():
            self.draw_neon_button(name, rect, self.hovered_btn == name)
