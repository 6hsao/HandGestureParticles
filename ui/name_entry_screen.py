import pygame
import math
import time
from ui.base_screen import BaseScreen

class NameEntryScreen(BaseScreen):
    def __init__(self, screen, manager):
        super().__init__(screen, manager)
        self.player_name = ""
        self.max_chars = 12
        self.input_rect = pygame.Rect(self.width // 2 - 200, 350, 400, 60)
        self.confirm_btn = pygame.Rect(self.width // 2 - 100, 450, 200, 50)
        self.hovered_btn = False
        self.active = True # 是否处于输入状态
        self.cursor_visible = True
        self.cursor_timer = 0
        pygame.key.start_text_input()

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered_btn = self.confirm_btn.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.confirm_btn.collidepoint(event.pos):
                self.confirm_name()
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self.confirm_name()
            elif event.key == pygame.K_BACKSPACE:
                self.player_name = self.player_name[:-1]
        elif event.type == pygame.TEXTINPUT:
            if len(self.player_name) < self.max_chars:
                self.player_name += event.text

    def confirm_name(self):
        if self.player_name.strip():
            self.manager.player_name = self.player_name.strip()
            self.manager.current_screen = "login"

    def update(self):
        # 光标闪烁逻辑
        self.cursor_timer += 1
        if self.cursor_timer >= 30:
            self.cursor_visible = not self.cursor_visible
            self.cursor_timer = 0

    def draw(self):
        # 1. 绘制科幻背景
        self.draw_sci_fi_bg()
        
        # 2. 绘制标题
        title_surf = self.title_font.render("欢迎来到对局", True, (255, 255, 255))
        title_rect = title_surf.get_rect(center=(self.width // 2, 180))
        # 标题外发光
        title_glow = self.title_font.render("欢迎来到对局", True, (0, 150, 255))
        self.screen.blit(title_glow, title_rect.move(2, 2))
        self.screen.blit(title_surf, title_rect)
        
        prompt_surf = self.font.render("请输入你的专属昵称：", True, (200, 200, 255))
        prompt_rect = prompt_surf.get_rect(center=(self.width // 2, 280))
        self.screen.blit(prompt_surf, prompt_rect)
        
        # 3. 绘制输入框 (带霓虹发光效果)
        pulse = (math.sin(time.time() * 5) + 1) / 2
        glow_color = (0, 150, 255)
        
        # 外发光
        for i in range(3):
            pygame.draw.rect(self.screen, (*glow_color, 50), self.input_rect.inflate(i*4, i*4), 1, border_radius=12)
            
        pygame.draw.rect(self.screen, (15, 15, 35), self.input_rect, border_radius=10)
        pygame.draw.rect(self.screen, glow_color, self.input_rect, 2, border_radius=10)
        
        # 4. 绘制输入的文字
        name_surf = self.font.render(self.player_name, True, (255, 255, 255))
        name_rect = name_surf.get_rect(midleft=(self.input_rect.left + 20, self.input_rect.centery))
        self.screen.blit(name_surf, name_rect)
        
        # 5. 绘制光标 (带呼吸效果)
        if self.cursor_visible:
            cursor_x = name_rect.right + 2 if self.player_name else self.input_rect.left + 20
            alpha = int(150 + 105 * pulse)
            pygame.draw.line(self.screen, (255, 255, 255, alpha), 
                            (cursor_x, self.input_rect.top + 15), 
                            (cursor_x, self.input_rect.bottom - 15), 2)
            
        # 6. 绘制确认按钮
        self.draw_neon_button("确认并进入", self.confirm_btn, self.hovered_btn)
