import cv2
import mediapipe as mp
import pygame
import numpy as np
import mediapipe.tasks as mp_tasks
from map import Map
import sys

# 导入 UI 模块
from ui.login_screen import LoginScreen
from ui.character_screen import CharacterScreen
from ui.map_screen import MapScreen
from ui.leaderboard_screen import LeaderboardScreen
from ui.name_entry_screen import NameEntryScreen

# 导入角色模块
from entities.player import BalancedPlayer, SpeedyPlayer, HighJumpPlayer

# 导入数据库
from database import Database

# --- 1. 初始化配置 ---
pygame.init()
WIDTH, HEIGHT = 1280, 720
TILE_SIZE = 40
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Hand Gesture Particles - AR操控游戏")
clock = pygame.time.Clock()

# --- 2. UI 状态管理器 ---
class ScreenManager:
    def __init__(self, screen):
        self.screen = screen
        self.db = Database()
        self.player_name = ""
        self.current_screen = "name_entry" # 初始进入昵称填写
        self.selected_player_type = 0 # 0: Balanced, 1: Speedy, 2: HighJump
        self.selected_map_type = 0    # 0: 训练场, 1: 荒原, 2: 禁区
        self.screens = {
            "name_entry": NameEntryScreen(screen, self),
            "login": LoginScreen(screen, self),
            "character": CharacterScreen(screen, self),
            "map": MapScreen(screen, self),
            "leaderboard": LeaderboardScreen(screen, self)
        }

        # 瓦片资源加载
        self.tile_images = {}
        import os
        tile_files = {
            "grass": "assets/images/tiles/grass_top.png",
            "dirt": "assets/images/tiles/grass_dirt.png",
            "sand_top": "assets/images/tiles/sand_top.png",
            "sand_dirt": "assets/images/tiles/sand_dirt.png",
            "stone_top": "assets/images/tiles/stone_top.png",
            "stone_dirt": "assets/images/tiles/stone_dirt.png"
        }
        for key, path in tile_files.items():
            if os.path.exists(path):
                img = pygame.image.load(path).convert_alpha()
                self.tile_images[key] = pygame.transform.scale(img, (TILE_SIZE, TILE_SIZE))

    def handle_event(self, event):
        if self.current_screen in self.screens:
            self.screens[self.current_screen].handle_event(event)

    def update(self):
        if hasattr(self.screens.get(self.current_screen), 'update'):
            self.screens[self.current_screen].update()
        # 如果是进入排行榜，则更新数据
        if self.current_screen == "leaderboard":
            self.screens["leaderboard"].update_scores()

    def draw(self):
        if self.current_screen in self.screens:
            self.screens[self.current_screen].draw()

manager = ScreenManager(screen)

# --- 3. 游戏核心逻辑 (原有逻辑整合) ---
latest_hand_landmarks = None
def results_callback(result, output_image, timestamp_ms):
    global latest_hand_landmarks
    latest_hand_landmarks = result

# MediaPipe 初始化
BaseOptions = mp_tasks.BaseOptions
HandLandmarker = mp_tasks.vision.HandLandmarker
HandLandmarkerOptions = mp_tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp_tasks.vision.RunningMode
options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path='hand_landmarker.task'),
    running_mode=VisionRunningMode.LIVE_STREAM,
    num_hands=1,
    result_callback=results_callback)
detector = HandLandmarker.create_from_options(options)

# 初始化游戏对象
game_map = Map(TILE_SIZE, WIDTH, HEIGHT)
player = BalancedPlayer() # 默认角色
camera_x = 0
hand_was_open = False
cap = cv2.VideoCapture(0)

# 游戏状态
is_paused = False
pause_menu_font = pygame.font.SysFont(["microsoftyahei", "simhei", "simsun", "arial"], 48, bold=True)
continue_rect = pygame.Rect(WIDTH // 2 - 150, HEIGHT // 2 - 60, 300, 60)
quit_rect = pygame.Rect(WIDTH // 2 - 150, HEIGHT // 2 + 20, 300, 60)

# 用于存储上一次的游戏状态，以便判断是否需要重新初始化
last_player_type = -1
last_map_type = -1

# --- 4. 主循环 ---
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            cap.release()
            detector.close()
            pygame.quit()
            cv2.destroyAllWindows()
            sys.exit()
        
        # 处理 ESC 键逻辑
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if manager.current_screen == "game":
                    is_paused = not is_paused
                else:
                    # 在非游戏界面按 ESC 退出
                    cap.release()
                    detector.close()
                    pygame.quit()
                    cv2.destroyAllWindows()
                    sys.exit()
        
        # 处理鼠标点击逻辑 (仅当暂停时)
        if is_paused and manager.current_screen == "game" and event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if continue_rect.collidepoint(event.pos):
                    is_paused = False
                elif quit_rect.collidepoint(event.pos):
                    is_paused = False
                    # 保存成绩到数据库
                    manager.db.save_score(manager.player_name, int(player.distance // 10), manager.selected_map_type)
                    manager.current_screen = "login"
                    # 返回时重置游戏状态
                    player.rect.x, player.rect.y = 100, HEIGHT - 120
                    player.vel_y = 0
                    player.distance = 0
                    player.speed = player.base_speed
                    game_map.reset()
                    camera_x = 0

        # UI 事件处理 (仅在非游戏界面或非暂停时)
        if not is_paused:
            manager.handle_event(event)

    # 状态更新
    manager.update()

    # A. 画面绘制逻辑
    if manager.current_screen != "game":
        is_paused = False # 切换界面时强制取消暂停
        manager.draw()
    else:
        # 检查是否需要根据 UI 选择重新初始化角色
        if last_player_type != manager.selected_player_type:
            if manager.selected_player_type == 0:
                player = BalancedPlayer()
            elif manager.selected_player_type == 1:
                player = SpeedyPlayer()
            elif manager.selected_player_type == 2:
                player = HighJumpPlayer()
            last_player_type = manager.selected_player_type
            # 切换角色时重置地图和位置
            game_map.reset()
            camera_x = 0

        # 检查是否需要根据 UI 选择重新初始化地图
        if last_map_type != manager.selected_map_type:
            game_map.reset(manager.selected_map_type)
            last_map_type = manager.selected_map_type
            # 切换地图时重置玩家位置
            player.rect.x, player.rect.y = 100, HEIGHT - 120
            player.vel_y = 0
            player.distance = 0
            camera_x = 0

        # 处于游戏界面时
        if not is_paused:
            # 只有不暂停时才运行游戏逻辑
            success, frame = cap.read()
            if not success: continue
            frame = cv2.flip(frame, 1)
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
            detector.detect_async(mp_image, pygame.time.get_ticks())

            is_open_hand = False
            if latest_hand_landmarks and latest_hand_landmarks.hand_landmarks:
                hand_landmarks = latest_hand_landmarks.hand_landmarks[0]
                fingers_up = [
                    hand_landmarks[8].y < hand_landmarks[6].y,
                    hand_landmarks[12].y < hand_landmarks[10].y,
                    hand_landmarks[16].y < hand_landmarks[14].y,
                    hand_landmarks[20].y < hand_landmarks[18].y
                ]
                is_jumping_gesture = fingers_up[0] and sum(fingers_up[1:]) <= 1
                if is_jumping_gesture and not hand_was_open:
                    player.jump()
                is_open_hand = is_jumping_gesture
                hand_was_open = is_jumping_gesture

            game_map.update(camera_x, player.speed)
            tiles = game_map.get_tiles()
            monsters = game_map.get_monsters()
            tiles_to_collide = [t["rect"] for t in tiles if abs(t["rect"].x - player.rect.x) < 200]
            
            is_dead = player.update(tiles_to_collide)
            for monster in monsters:
                if player.rect.colliderect(monster["rect"]):
                    if player.vel_y > 0 and player.rect.bottom < monster["rect"].centery + 10:
                        game_map.kill_monster(monster)
                        player.vel_y = -12
                    else:
                        is_dead = True
                        break

            if is_dead:
                # 死亡时保存成绩
                manager.db.save_score(manager.player_name, int(player.distance // 10), manager.selected_map_type)
                
                player.rect.x, player.rect.y = 100, HEIGHT - 120
                player.vel_y = 0
                player.distance = 0
                player.speed = player.base_speed
                game_map.reset()
                camera_x = 0
            else:
                camera_x = max(0, player.rect.centerx - WIDTH // 2)

        # 游戏渲染 (即使暂停也要渲染背景，只是不更新)
        # 获取当前所有的 tiles 和 monsters 以便暂停时渲染
        tiles = game_map.get_tiles()
        monsters = game_map.get_monsters()
        
        # 背景渐变，基于地图类型
        bg_top = game_map.bg_color_top
        bg_bottom = (255, 255, 255) if game_map.map_type == 0 else (150, 150, 150)
        
        for i in range(HEIGHT):
            color = (
                int(bg_top[0] + (bg_bottom[0] - bg_top[0]) * i / HEIGHT),
                int(bg_top[1] + (bg_bottom[1] - bg_top[1]) * i / HEIGHT),
                int(bg_top[2] + (bg_bottom[2] - bg_top[2]) * i / HEIGHT)
            )
            pygame.draw.line(screen, color, (0, i), (WIDTH, i))
        
        for tile_data in tiles:
            tile = tile_data["rect"]
            if camera_x - TILE_SIZE < tile.x < camera_x + WIDTH:
                draw_rect = tile.copy()
                draw_rect.x -= camera_x
                
                # 地图瓦片渲染
                t_type = tile_data["type"]
                img_key = None
                if t_type == "grass":
                    img_key = "grass"
                elif t_type == "dirt":
                    img_key = "dirt"
                elif t_type == "gray_dirt":
                    img_key = "sand_dirt"
                elif t_type == "dark_dirt":
                    img_key = "stone_dirt"
                
                # 如果是顶部瓦片，根据地图类型选择 top 图片
                if t_type == "grass":
                    if game_map.map_type == 1: img_key = "sand_top"
                    elif game_map.map_type == 2: img_key = "stone_top"
                    else: img_key = "grass"

                if img_key in manager.tile_images:
                    screen.blit(manager.tile_images[img_key], draw_rect)
                else:
                    # 备用纯色渲染
                    if t_type == "grass":
                        color = (34, 139, 34)
                        border_color = (50, 205, 50)
                    elif t_type == "gray_dirt":
                        color = (80, 80, 80)
                        border_color = (100, 100, 100)
                    elif t_type == "dark_dirt":
                        color = (40, 10, 40)
                        border_color = (80, 20, 80)
                    else: # dirt
                        color = (139, 69, 19)
                        border_color = (100, 50, 10)
                    
                    pygame.draw.rect(screen, color, draw_rect)
                    if t_type == "grass":
                        pygame.draw.rect(screen, border_color, draw_rect, 2)
                    else:
                        pygame.draw.rect(screen, border_color, draw_rect, 1)

        for monster in monsters:
            m_rect = monster["rect"].copy()
            m_rect.x -= camera_x
            color = (255, 0, 0) if monster["type"] == "red" else (0, 100, 255)
            pygame.draw.rect(screen, color, m_rect) 
            pygame.draw.circle(screen, (255, 255, 255), (m_rect.x + 10, m_rect.y + 10), 3)
            pygame.draw.circle(screen, (255, 255, 255), (m_rect.x + 30, m_rect.y + 10), 3)
        
        player.draw(screen, camera_x)
        
        # 字体设置
        font_names = ["microsoftyahei", "simhei", "simsun", "arial"]
        font = pygame.font.SysFont(font_names, 32)
        
        # 绘制 UI 信息
        screen.blit(font.render(f"Distance: {int(player.distance // 10)}m", True, (255, 255, 255)), (20, 20))
        speed_text = font.render(f"Speed: {player.speed:.1f}", True, (255, 255, 255))
        screen.blit(speed_text, (20, 60))
        
        # 右上角菜单提示 (美观字体)
        hint_font = pygame.font.SysFont(font_names, 24, italic=True)
        hint_text = hint_font.render("ESC: 游戏菜单", True, (255, 255, 255))
        screen.blit(hint_text, (WIDTH - hint_text.get_width() - 20, 20))

        # 暂停菜单逻辑
        if is_paused:
            # 半透明遮罩
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            screen.blit(overlay, (0, 0))
            
            # 绘制菜单选项
            mouse_pos = pygame.mouse.get_pos()
            
            # 继续游戏按钮
            is_hover_cont = continue_rect.collidepoint(mouse_pos)
            cont_color = (100, 255, 100) if is_hover_cont else (200, 255, 200)
            pygame.draw.rect(screen, (50, 50, 50), continue_rect, border_radius=15)
            pygame.draw.rect(screen, cont_color, continue_rect, 3, border_radius=15)
            cont_text = pause_menu_font.render("继续游戏", True, cont_color)
            screen.blit(cont_text, cont_text.get_rect(center=continue_rect.center))
            
            # 返回主界面按钮
            is_hover_quit = quit_rect.collidepoint(mouse_pos)
            quit_color = (255, 100, 100) if is_hover_quit else (255, 200, 200)
            pygame.draw.rect(screen, (50, 50, 50), quit_rect, border_radius=15)
            pygame.draw.rect(screen, quit_color, quit_rect, 3, border_radius=15)
            quit_text = pause_menu_font.render("返回主界面", True, quit_color)
            screen.blit(quit_text, quit_text.get_rect(center=quit_rect.center))
        else:
            # 只有不暂停时才显示摄像头预览
            if 'frame_rgb' in locals():
                cam_small = cv2.resize(frame_rgb, (240, 180))
                cam_surface = pygame.surfarray.make_surface(cam_small.swapaxes(0, 1))
                screen.blit(cam_surface, (WIDTH - 250, HEIGHT - 190))
                pygame.draw.rect(screen, (255, 255, 255), (WIDTH - 250, HEIGHT - 190, 240, 180), 2)

    pygame.display.flip()
    clock.tick(60)
