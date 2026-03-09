import pygame
import math
import time
from ui.base_screen import BaseScreen

class MapScreen(BaseScreen):
    def __init__(self, screen, manager):
        super().__init__(screen, manager)
        self.maps = [
            {"name": "训练场", "unlocked": True, "info": "简单 - 红色怪物"},
            {"name": "荒原",   "unlocked": True, "info": "中等 - 混合怪物"},
            {"name": "禁区",   "unlocked": True, "info": "困难 - 极速怪物"}
        ]
        self.selected_idx = 0
        self.map_rects = []
        for i in range(len(self.maps)):
            rect = pygame.Rect(self.width // 4 * (i+1) - 100, 300, 200, 150)
            self.map_rects.append(rect)
        
        self.back_btn = pygame.Rect(50, 50, 120, 40)
        self.start_btn = pygame.Rect(self.width // 2 - 100, 600, 200, 50)
        self.hovered_btn = None

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered_btn = None
            if self.back_btn.collidepoint(event.pos): self.hovered_btn = "back"
            if self.start_btn.collidepoint(event.pos): self.hovered_btn = "start"
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.back_btn.collidepoint(event.pos):
                    self.manager.current_screen = "login"
                elif self.start_btn.collidepoint(event.pos):
                    # 同步地图选择并进入游戏
                    self.manager.selected_map_type = self.selected_idx
                    self.manager.current_screen = "game"
                for i, rect in enumerate(self.map_rects):
                    if rect.collidepoint(event.pos) and self.maps[i]["unlocked"]:
                        self.selected_idx = i

    def draw(self):
        # 1. 绘制科幻背景
        self.draw_sci_fi_bg()
        
        # 2. 绘制返回按钮
        self.draw_neon_button("返回", self.back_btn, self.hovered_btn == "back")
        
        # 3. 绘制标题
        title_surf = self.title_font.render("关卡选择", True, (255, 255, 255))
        title_rect = title_surf.get_rect(center=(self.width // 2, 120))
        # 全息效果
        title_glow = self.title_font.render("关卡选择", True, (0, 150, 255))
        self.screen.blit(title_glow, title_rect.move(2, 2))
        self.screen.blit(title_surf, title_rect)
        
        # 4. 绘制关卡缩略图
        pulse = (math.sin(time.time() * 5) + 1) / 2
        
        # 定义关卡主题色
        map_colors = [
            (0, 255, 150),   # 训练场: 霓虹绿
            (255, 200, 0),   # 荒原: 霓虹黄
            (255, 50, 50)    # 禁区: 霓虹红
        ]
        
        for i, level in enumerate(self.maps):
            rect = self.map_rects[i]
            is_selected = self.selected_idx == i
            theme_color = map_colors[i]
            
            # 绘制底座发光
            if is_selected:
                glow_rect = rect.inflate(30, 30)
                glow_surf = pygame.Surface(glow_rect.size, pygame.SRCALPHA)
                alpha = int(40 + 30 * pulse)
                pygame.draw.rect(glow_surf, (*theme_color, alpha), glow_surf.get_rect(), border_radius=15)
                self.screen.blit(glow_surf, glow_rect)
                
                # 选中边框脉冲
                pygame.draw.rect(self.screen, (255, 255, 255), rect.inflate(15, 15), 3, border_radius=12)
            
            # 绘制关卡框 (带金属边框)
            pygame.draw.rect(self.screen, (15, 15, 30), rect, border_radius=10)
            pygame.draw.rect(self.screen, theme_color, rect, 2, border_radius=10)
            
            # 名字展示
            name_surf = self.font.render(level["name"], True, (255, 255, 255))
            name_rect = name_surf.get_rect(center=(rect.centerx, rect.top - 35))
            if is_selected:
                name_glow = self.font.render(level["name"], True, theme_color)
                self.screen.blit(name_glow, name_rect.move(1, 1))
            self.screen.blit(name_surf, name_rect)
            
            # 5. 绘制关卡详细信息 (仅限选中)
            if is_selected:
                info_rect = pygame.Rect(self.width // 2 - 200, 480, 400, 80)
                pygame.draw.rect(self.screen, (15, 15, 35, 180), info_rect, border_radius=10)
                pygame.draw.rect(self.screen, theme_color, info_rect, 1, border_radius=10)
                
                info_surf = self.font.render(level["info"], True, (220, 220, 255))
                info_rect_text = info_surf.get_rect(center=info_rect.center)
                self.screen.blit(info_surf, info_rect_text)

        # 6. 绘制开始按钮
        self.draw_neon_button("开始游戏", self.start_btn, self.hovered_btn == "start")
