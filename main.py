import cv2
import mediapipe as mp
import pygame
import numpy as np
import mediapipe.tasks as mp_tasks
from map import Map
import sys

# --- 1. 初始化配置 ---
pygame.init()
WIDTH, HEIGHT = 1280, 720
TILE_SIZE = 40
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AR操控")
clock = pygame.time.Clock()

latest_hand_landmarks = None
def results_callback(result, output_image, timestamp_ms):
    global latest_hand_landmarks
    latest_hand_landmarks = result

# MediaPipe 初始化 (确保文件存在)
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

# --- 2. 游戏对象 (新增二连跳逻辑) ---
class Player:
    def __init__(self):
        self.rect = pygame.Rect(100, HEIGHT - 120, 40, 60)
        self.vel_y = 0
        self.on_ground = False
        self.base_speed = 5
        self.speed = self.base_speed
        self.jump_power = -15
        self.gravity = 0.8
        self.jump_count = 0  # 追踪跳跃次数
        self.max_jumps = 2   # 支持二连跳
        self.distance = 0    # 行走路程
        self.max_speed = 15  # 最大限制速度

    def update(self, tiles):
        # 随路程增加速度和跳跃感
        speed_multiplier = 1 + (self.distance / 15000) # 稍微放缓加速曲线
        self.speed = min(self.max_speed, self.base_speed * speed_multiplier)
        
        # 动态调整跳跃和重力，确保高速下依然手感良好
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
                    self.jump_count = 0 # 触地重置跳跃次数
                elif self.vel_y < 0:
                    self.rect.top = tile.bottom
                    self.vel_y = 0

        self.rect.x += self.speed
        # 更新路程 (以初始位置为基准的 x 坐标)
        self.distance = max(self.distance, self.rect.x - 100)
        
        for tile in tiles:
            if self.rect.colliderect(tile):
                if self.speed > 0: self.rect.right = tile.left
                elif self.speed < 0: self.rect.left = tile.right

        # 如果掉出屏幕底端，返回死亡状态
        if self.rect.top > HEIGHT:
            return True
        return False

    def jump(self):
        if self.jump_count < self.max_jumps: # 判断是否还能跳
            # 根据当前速度计算跳跃力度
            dynamic_jump_power = self.jump_power * (1 + (self.speed - self.base_speed) / 40)
            self.vel_y = dynamic_jump_power
            self.jump_count += 1
            self.on_ground = False

    def draw(self, surface, camera_x):
        draw_rect = self.rect.copy()
        draw_rect.x -= camera_x
        # 绘制身体
        pygame.draw.rect(surface, (255, 200, 0), draw_rect)
        # 绘制黑色的眼睛
        eye_y = draw_rect.y + 15
        pygame.draw.circle(surface, (0, 0, 0), (draw_rect.x + 12, eye_y), 4)
        pygame.draw.circle(surface, (0, 0, 0), (draw_rect.x + 28, eye_y), 4)
        # 绘制帅气的眉毛
        pygame.draw.line(surface, (0, 0, 0), (draw_rect.x + 8, eye_y - 8), (draw_rect.x + 16, eye_y - 5), 2)
        pygame.draw.line(surface, (0, 0, 0), (draw_rect.x + 32, eye_y - 8), (draw_rect.x + 24, eye_y - 5), 2)
        # 绘制嘴巴 (小小的微笑)
        pygame.draw.arc(surface, (0, 0, 0), (draw_rect.x + 10, draw_rect.y + 25, 20, 15), 3.14, 0, 2)

# 初始化
game_map = Map(TILE_SIZE, WIDTH, HEIGHT)
tiles = game_map.get_tiles()
player = Player()
camera_x = 0
hand_was_open = False # [补充点 2] 记录上一帧手势状态

# --- 3. 主循环 ---
cap = cv2.VideoCapture(0)
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            cap.release()
            detector.close()
            pygame.quit()
            cv2.destroyAllWindows()
            sys.exit()

    success, frame = cap.read()
    if not success: continue
    frame = cv2.flip(frame, 1)
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
    detector.detect_async(mp_image, pygame.time.get_ticks())

    # 手势检测与防抖触发
    is_open_hand = False
    if latest_hand_landmarks and latest_hand_landmarks.hand_landmarks:
        hand_landmarks = latest_hand_landmarks.hand_landmarks[0]
        fingers_up = [
            hand_landmarks[8].y < hand_landmarks[6].y,
            hand_landmarks[12].y < hand_landmarks[10].y,
            hand_landmarks[16].y < hand_landmarks[14].y,
            hand_landmarks[20].y < hand_landmarks[18].y
        ]
        # 检测跳跃手势：食指向上 (比全手掌张开更轻松)
        # 允许一点误差：食指必须向上，其他三指最多只能有一根向上
        is_jumping_gesture = fingers_up[0] and sum(fingers_up[1:]) <= 1
       
        if is_jumping_gesture and not hand_was_open:
            player.jump()
        
        is_open_hand = is_jumping_gesture
        hand_was_open = is_jumping_gesture # 更新历史状态

    # B. 更新地图
    game_map.update(camera_x, player.speed)
    tiles = game_map.get_tiles()
    monsters = game_map.get_monsters()
    
    # 过滤出视野内的瓦片用于碰撞检测
    tiles_to_collide = [t["rect"] for t in tiles if abs(t["rect"].x - player.rect.x) < 200]
    
    # C. 游戏逻辑更新
    is_dead = player.update(tiles_to_collide)
    
    # 检测怪物碰撞
    for monster in monsters:
        if player.rect.colliderect(monster["rect"]):
            # 检查是否是“踩”到头部 (玩家正在向下掉落，且玩家底部在怪物中心线以上)
            if player.vel_y > 0 and player.rect.bottom < monster["rect"].centery + 10:
                game_map.kill_monster(monster)
                player.vel_y = -12 # 踩死怪物后弹起
            else:
                is_dead = True
                break

    if is_dead:
        # 重置玩家状态
        player.rect.x = 100
        player.rect.y = HEIGHT - 120
        player.vel_y = 0
        player.distance = 0
        player.speed = player.base_speed
        # 重置地图
        game_map.reset()
        tiles = game_map.get_tiles()
        camera_x = 0
    else:
        # 摄像机跟随
        camera_x = max(0, player.rect.centerx - WIDTH // 2)

    # D. 渲染阶段
    # 1. 绘制渐变背景
    for i in range(HEIGHT):
        color = (
            int(50 + (100 - 50) * i / HEIGHT),
            int(150 + (200 - 150) * i / HEIGHT),
            int(255)
        )
        pygame.draw.line(screen, color, (0, i), (WIDTH, i))
    
    # 2. 画地图 (仅画在视野内的瓦片)
    for tile_data in tiles:
        tile = tile_data["rect"]
        if camera_x - TILE_SIZE < tile.x < camera_x + WIDTH:
            draw_rect = tile.copy()
            draw_rect.x -= camera_x
            
            # 根据类型上色：草地绿 vs 泥土棕
            color = (34, 139, 34) if tile_data["type"] == "grass" else (139, 69, 19)
            pygame.draw.rect(screen, color, draw_rect)
            if tile_data["type"] == "grass": # 草地亮边
                pygame.draw.rect(screen, (50, 205, 50), draw_rect, 2)
            else: # 泥土纹理感
                pygame.draw.rect(screen, (100, 50, 10), draw_rect, 1)

    # 3. 绘制怪物
    for monster in monsters:
        m_rect = monster["rect"].copy()
        m_rect.x -= camera_x
        color = (255, 0, 0) if monster["type"] == "red" else (0, 100, 255)
        pygame.draw.rect(screen, color, m_rect) 
        # 画个简单的眼睛
        eye_color = (255, 255, 255)
        pygame.draw.circle(screen, eye_color, (m_rect.x + 10, m_rect.y + 10), 3)
        pygame.draw.circle(screen, eye_color, (m_rect.x + 30, m_rect.y + 10), 3)
        if monster["type"] == "blue": # 蓝色怪物画个愤怒的眉毛
            pygame.draw.line(screen, (0, 0, 0), (m_rect.x + 5, m_rect.y + 5), (m_rect.x + 15, m_rect.y + 8), 2)
            pygame.draw.line(screen, (0, 0, 0), (m_rect.x + 35, m_rect.y + 5), (m_rect.x + 25, m_rect.y + 8), 2)
    
    player.draw(screen, camera_x)

    # 绘制路程 UI
    font = pygame.font.SysFont("Arial", 32)
    dist_text = font.render(f"Distance: {int(player.distance // 10)}m", True, (255, 255, 255))
    screen.blit(dist_text, (20, 20))
    
    speed_text = font.render(f"Speed: {player.speed:.1f}", True, (255, 255, 255))
    screen.blit(speed_text, (20, 60))

    # F. 绘制状态文字 (提示用户当前手势)
    status_text = "JUMPING!" if is_open_hand else "Point Index Up to Jump (食指向上跳跃)"
    color = (0, 255, 0) if is_open_hand else (255, 255, 255)
    status_surf = font.render(status_text, True, color)
    screen.blit(status_surf, (20, 100))

    # 摄像头预览 (保持不变)
    cam_small = cv2.resize(frame_rgb, (240, 180))
    cam_surface = pygame.surfarray.make_surface(cam_small.swapaxes(0, 1))
    screen.blit(cam_surface, (WIDTH - 250, HEIGHT - 190))
    pygame.draw.rect(screen, (255, 255, 255), (WIDTH - 250, HEIGHT - 190, 240, 180), 2)

    pygame.display.flip()
    clock.tick(60)

    