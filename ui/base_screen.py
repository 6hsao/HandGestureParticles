import pygame
import math
import time

class BaseScreen:
    def __init__(self, screen, manager):
        self.screen = screen
        self.manager = manager
        self.width, self.height = screen.get_size()
        # 使用支持中文的系统字体，按优先级排列：微软雅黑、黑体、宋体、Arial
        font_names = ["microsoftyahei", "simhei", "simsun", "arial"]
        self.font = pygame.font.SysFont(font_names, 32)
        self.title_font = pygame.font.SysFont(font_names, 64, bold=True)
        self.timer = 0

    def handle_event(self, event):
        pass

    def update(self):
        self.timer += 1

    def draw(self):
        pass

    def draw_button(self, text, rect, is_hovered):
        # 基础按钮样式 (保留兼容性)
        color = (100, 100, 255) if is_hovered else (50, 50, 200)
        pygame.draw.rect(self.screen, color, rect, border_radius=10)
        pygame.draw.rect(self.screen, (255, 255, 255), rect, 2, border_radius=10)
        
        text_surf = self.font.render(text, True, (255, 255, 255))
        text_rect = text_surf.get_rect(center=rect.center)
        self.screen.blit(text_surf, text_rect)

    def draw_neon_button(self, text, rect, is_hovered, is_clicked=False):
        """绘制具有科幻感和霓虹效果的按钮"""
        # 呼吸灯效果强度
        pulse = (math.sin(time.time() * 5) + 1) / 2
        
        # 颜色配置 (蓝紫色调)
        bg_color = (15, 15, 35)
        border_color = (0, 150, 255) if not is_hovered else (0, 200, 255)
        if is_clicked: border_color = (255, 255, 255)
        
        # 1. 绘制阴影和发光底色
        glow_rect = rect.inflate(10, 10)
        glow_alpha = int(50 + 50 * pulse) if is_hovered else 30
        glow_surf = pygame.Surface(glow_rect.size, pygame.SRCALPHA)
        pygame.draw.rect(glow_surf, (*border_color, glow_alpha), glow_surf.get_rect(), border_radius=15)
        self.screen.blit(glow_surf, glow_rect)
        
        # 2. 绘制按钮主体 (金属质感)
        pygame.draw.rect(self.screen, bg_color, rect, border_radius=12)
        
        # 3. 绘制霓虹外框 (带脉冲效果)
        thickness = 2 if not is_hovered else 3
        if is_hovered:
            # 增强边缘脉冲
            pulse_color = [min(255, c + int(55 * pulse)) for c in border_color]
            pygame.draw.rect(self.screen, pulse_color, rect, thickness, border_radius=12)
        else:
            pygame.draw.rect(self.screen, border_color, rect, thickness, border_radius=12)
            
        # 4. 绘制内部全息线条装饰
        if is_hovered:
            line_y = rect.top + (rect.height * pulse)
            pygame.draw.line(self.screen, (*border_color, 100), (rect.left+5, line_y), (rect.right-5, line_y), 1)

        # 5. 绘制文字
        text_color = (255, 255, 255)
        if is_hovered:
            text_color = (200, 240, 255)
        text_surf = self.font.render(text, True, text_color)
        text_rect = text_surf.get_rect(center=rect.center)
        
        # 文字微弱发光
        if is_hovered:
            offset_surf = self.font.render(text, True, (*border_color, 100))
            self.screen.blit(offset_surf, text_rect.move(1, 1))
            
        self.screen.blit(text_surf, text_rect)

    def draw_sci_fi_bg(self):
        """绘制科幻风格背景 (网格、霓虹线条、渐变)"""
        # 1. 基础深蓝紫色渐变
        for i in range(self.height):
            # 从深紫 (20, 0, 40) 到深蓝 (0, 10, 30)
            r = max(0, 20 - int(20 * i / self.height))
            g = int(10 * i / self.height)
            b = 40 - int(10 * i / self.height)
            pygame.draw.line(self.screen, (r, g, b), (0, i), (self.width, i))
            
        # 2. 动态网格
        grid_size = 60
        grid_color = (30, 30, 80)
        offset = (time.time() * 20) % grid_size
        
        # 垂直线 (带透视感微调)
        for x in range(0, self.width + grid_size, grid_size):
            pygame.draw.line(self.screen, grid_color, (x, 0), (x, self.height), 1)
            
        # 水平线
        for y in range(0, self.height + grid_size, grid_size):
            pygame.draw.line(self.screen, grid_color, (0, y + offset), (self.width, y + offset), 1)
            
        # 3. 装饰性电路/霓虹线条
        # 随机画几条横跨屏幕的细亮线
        line_color = (0, 100, 255, 50)
        t = time.time()
        for i in range(3):
            y_pos = int((self.height * 0.2 + i * 200 + t * 30) % self.height)
            alpha = int(40 + 20 * math.sin(t + i))
            s = pygame.Surface((self.width, 2), pygame.SRCALPHA)
            s.fill((0, 150, 255, alpha))
            self.screen.blit(s, (0, y_pos))

    def draw_gradient_bg(self):
        # 保持旧方法用于其他界面
        for i in range(self.height):
            color = (
                int(30 + (60 - 30) * i / self.height),
                int(30 + (60 - 30) * i / self.height),
                int(80 + (120 - 80) * i / self.height)
            )
            pygame.draw.line(self.screen, color, (0, i), (self.width, i))
