import pygame
import math
import time
from ui.base_screen import BaseScreen

class CharacterScreen(BaseScreen):
    def __init__(self, screen, manager):
        super().__init__(screen, manager)
        self.characters = [
            {"name": "平衡者", "speed": 10, "jump": -15, "color": (255, 200, 0), "image": "assets/images/char_balanced.png"},
            {"name": "极速者", "speed": 13, "jump": -13, "color": (0, 200, 255), "image": "assets/images/char_speedy.png"},
            {"name": "飞跃者", "speed": 6, "jump": -17, "color": (200, 255, 0), "image": "assets/images/char_highjump.png"}
        ]
        self.char_images = []
        import os
        for char in self.characters:
            if os.path.exists(char["image"]):
                img = pygame.image.load(char["image"]).convert_alpha()
                img = pygame.transform.scale(img, (100, 100))
                self.char_images.append(img)
            else:
                self.char_images.append(None)

        self.selected_idx = 0
        self.char_rects = []
        for i in range(len(self.characters)):
            rect = pygame.Rect(self.width // 4 * (i+1) - 50, 300, 100, 100)
            self.char_rects.append(rect)
        
        self.back_btn = pygame.Rect(50, 50, 120, 40)
        self.confirm_btn = pygame.Rect(self.width // 2 - 100, 600, 200, 50)
        self.hovered_btn = None

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered_btn = None
            if self.back_btn.collidepoint(event.pos): self.hovered_btn = "back"
            if self.confirm_btn.collidepoint(event.pos): self.hovered_btn = "confirm"
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.back_btn.collidepoint(event.pos):
                    self.manager.current_screen = "login"
                elif self.confirm_btn.collidepoint(event.pos):
                    # 确认选择并更新管理器中的玩家类型
                    self.manager.selected_player_type = self.selected_idx
                    self.manager.current_screen = "login"
                for i, rect in enumerate(self.char_rects):
                    if rect.collidepoint(event.pos):
                        self.selected_idx = i

    def draw(self):
        # 1. 绘制科幻背景
        self.draw_sci_fi_bg()
        
        # 2. 绘制返回按钮
        self.draw_neon_button("返回", self.back_btn, self.hovered_btn == "back")
        
        # 3. 绘制标题
        title_surf = self.title_font.render("角色选择", True, (255, 255, 255))
        title_rect = title_surf.get_rect(center=(self.width // 2, 120))
        # 全息发光效果
        title_glow = self.title_font.render("角色选择", True, (0, 150, 255))
        self.screen.blit(title_glow, title_rect.move(2, 2))
        self.screen.blit(title_surf, title_rect)
        
        # 4. 绘制角色卡片
        pulse = (math.sin(time.time() * 5) + 1) / 2
        
        for i, char in enumerate(self.characters):
            rect = self.char_rects[i]
            color = char["color"]
            is_selected = self.selected_idx == i
            
            # 绘制全息底座/发光
            if is_selected:
                # 底部发光
                glow_rect = rect.inflate(40, 40)
                glow_surf = pygame.Surface(glow_rect.size, pygame.SRCALPHA)
                alpha = int(60 + 40 * pulse)
                pygame.draw.rect(glow_surf, (*color, alpha), glow_surf.get_rect(), border_radius=20)
                self.screen.blit(glow_surf, glow_rect)
                
                # 选中边框脉冲
                pygame.draw.rect(self.screen, (255, 255, 255), rect.inflate(20, 20), 3, border_radius=15)
            
            # 绘制背景框
            pygame.draw.rect(self.screen, (20, 20, 40), rect, border_radius=12)
            pygame.draw.rect(self.screen, color, rect, 2, border_radius=12)
            
            # 绘制角色图片/形状
            if self.char_images[i]:
                # 浮动动画
                offset_y = math.sin(time.time() * 3 + i) * 10 if is_selected else 0
                self.screen.blit(self.char_images[i], rect.move(0, offset_y))
            else:
                pygame.draw.rect(self.screen, color, rect, border_radius=10)
            
            # 绘制角色名字 (霓虹风格)
            name_surf = self.font.render(char["name"], True, (255, 255, 255))
            name_rect = name_surf.get_rect(center=(rect.centerx, rect.top - 40))
            if is_selected:
                name_glow = self.font.render(char["name"], True, color)
                self.screen.blit(name_glow, name_rect.move(1, 1))
            self.screen.blit(name_surf, name_rect)
            
            # 5. 绘制属性面板 (仅限选中角色)
            if is_selected:
                info_rect = pygame.Rect(self.width // 2 - 150, 440, 300, 100)
                pygame.draw.rect(self.screen, (15, 15, 35, 200), info_rect, border_radius=10)
                pygame.draw.rect(self.screen, color, info_rect, 1, border_radius=10)
                
                info_y = 450
                speed_surf = self.font.render(f"速度: {char['speed']}", True, (200, 255, 200))
                jump_surf = self.font.render(f"跳跃: {abs(char['jump'])}", True, (200, 255, 200))
                
                self.screen.blit(speed_surf, (self.width // 2 - speed_surf.get_width() // 2, info_y))
                self.screen.blit(jump_surf, (self.width // 2 - jump_surf.get_width() // 2, info_y + 40))

        # 6. 绘制确认按钮
        self.draw_neon_button("确认选择", self.confirm_btn, self.hovered_btn == "confirm")
