import pygame
from ui.base_screen import BaseScreen

class LeaderboardScreen(BaseScreen):
    def __init__(self, screen, manager):
        super().__init__(screen, manager)
        self.map_names = ["训练场", "荒原", "禁区"]
        self.selected_map_idx = 0
        self.back_btn = pygame.Rect(50, 50, 120, 40)
        self.hovered_btn = None
        self.top_scores = []
        self.map_tabs = []
        for i in range(3):
            rect = pygame.Rect(self.width // 4 * (i+1) - 100, 180, 200, 40)
            self.map_tabs.append(rect)

    def update_scores(self):
        """从数据库拉取最新分数"""
        self.top_scores = self.manager.db.get_top_scores(self.selected_map_idx)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered_btn = None
            if self.back_btn.collidepoint(event.pos): self.hovered_btn = "back"
            for i, rect in enumerate(self.map_tabs):
                if rect.collidepoint(event.pos): self.hovered_btn = f"map_{i}"
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.back_btn.collidepoint(event.pos):
                    self.manager.current_screen = "login"
                for i, rect in enumerate(self.map_tabs):
                    if rect.collidepoint(event.pos):
                        self.selected_map_idx = i
                        self.update_scores()

    def draw(self):
        self.draw_gradient_bg()
        
        # 绘制返回按钮
        self.draw_button("返回", self.back_btn, self.hovered_btn == "back")
        
        # 绘制标题
        title_surf = self.title_font.render("排行榜 (前十名)", True, (255, 255, 255))
        title_rect = title_surf.get_rect(center=(self.width // 2, 100))
        self.screen.blit(title_surf, title_rect)
        
        # 绘制地图选项卡 (Tabs)
        for i, name in enumerate(self.map_names):
            rect = self.map_tabs[i]
            is_hover = self.hovered_btn == f"map_{i}"
            is_selected = self.selected_map_idx == i
            
            color = (150, 150, 255) if is_hover or is_selected else (80, 80, 150)
            pygame.draw.rect(self.screen, color, rect, border_radius=5)
            if is_selected:
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 2, border_radius=5)
            
            text_surf = self.font.render(name, True, (255, 255, 255))
            text_rect = text_surf.get_rect(center=rect.center)
            self.screen.blit(text_surf, text_rect)
        
        # 绘制表格头
        header_y = 250
        headers = ["排名", "玩家昵称", "最高距离", "日期"]
        for i, header in enumerate(headers):
            surf = self.font.render(header, True, (200, 200, 255))
            self.screen.blit(surf, (self.width // 5 * (i+1) - 50, header_y))
        
        # 绘制玩家得分列表
        if not self.top_scores:
            empty_surf = self.font.render("暂无记录", True, (150, 150, 150))
            empty_rect = empty_surf.get_rect(center=(self.width // 2, 450))
            self.screen.blit(empty_surf, empty_rect)
        else:
            for i, score in enumerate(self.top_scores):
                row_y = header_y + 50 + i * 40
                is_current_player = score["name"] == self.manager.player_name
                
                # 设置字体颜色
                if i == 0: color = (255, 215, 0) # 金色
                elif i == 1: color = (192, 192, 192) # 银色
                elif i == 2: color = (205, 127, 50) # 铜色
                elif is_current_player: color = (100, 255, 100) # 绿色高亮
                else: color = (255, 255, 255)
                
                # 获取分数对应的文字 (如果是第一名，加粗/高亮)
                font_to_use = self.font
                if i < 3:
                    font_to_use = pygame.font.SysFont(["microsoftyahei", "simhei", "simsun", "arial"], 34, bold=True)
                
                rank_surf = font_to_use.render(str(i+1), True, color)
                name_surf = font_to_use.render(score["name"], True, color)
                score_surf = font_to_use.render(f"{score['score']}m", True, color)
                date_surf = font_to_use.render(score["date"].split(" ")[0], True, color)
                
                self.screen.blit(rank_surf, (self.width // 5 * 1 - 50, row_y))
                self.screen.blit(name_surf, (self.width // 5 * 2 - 50, row_y))
                self.screen.blit(score_surf, (self.width // 5 * 3 - 50, row_y))
                self.screen.blit(date_surf, (self.width // 5 * 4 - 50, row_y))
                
                # 绘制细线分割
                pygame.draw.line(self.screen, (60, 60, 60), (100, row_y + 35), (self.width - 100, row_y + 35))
