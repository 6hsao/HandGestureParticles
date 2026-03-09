import pygame
import random

import time

# =====================
# 配置常量
# =====================
CHUNK_TILES = 20       # 每个 Chunk 的瓦片列数
VISIBLE_CHUNKS = 4     # 左右加载的 Chunk 范围

class Map:
    def __init__(self, tile_size, width, height, seed=None):
        self.tile_size = tile_size
        self.width = width
        self.height = height
        # 每次启动使用当前时间戳作为随机种子，确保地图更新
        self.seed = seed if seed is not None else int(time.time())

        # chunk_index -> tiles
        self.chunks = {}
        self.monsters = {} # chunk_index -> monsters
        self.all_tiles_cache = []
        self.all_monsters_cache = []

        # 初始加载
        self.update(0, 0)

    def reset(self):
        self.chunks.clear()
        self.monsters.clear()
        self.all_tiles_cache = []
        self.all_monsters_cache = []
        self.update(0, 0)

    # =====================
    # Chunk 生成（确定性）
    # =====================
    def generate_chunk(self, chunk_index, current_speed=0):
        if chunk_index in self.chunks:
            return

        rng = random.Random(self.seed + chunk_index)
        tiles = []
        monsters = []

        chunk_start_x = chunk_index * CHUNK_TILES * self.tile_size
        base_y = self.height - self.tile_size * 2
        last_y = base_y
        step_active = False

        for i in range(CHUNK_TILES):
            current_x = chunk_start_x + i * self.tile_size
            r = rng.random()

            # ===== 出生点保护 =====
            if chunk_index == 0 and i < 10:
                r = 0.1
                last_y = base_y
                step_active = False

            # ===== 阶梯逻辑 =====
            if step_active:
                last_y = base_y
                step_active = False
            else:
                if r < 0.15:
                    last_y = base_y + rng.choice([-self.tile_size, self.tile_size])
                    step_active = True
                else:
                    last_y = base_y

            # ===== 主地面 =====
            is_ground = False
            if r < 0.75:
                is_ground = True
                for y in range(int(last_y), self.height, self.tile_size):
                    tile_type = "grass" if y == last_y else "dirt"
                    tiles.append({
                        "rect": pygame.Rect(current_x, y, self.tile_size, self.tile_size),
                        "type": tile_type
                    })

            # ===== 悬浮平台 =====
            elif r < 0.9:
                plat_y = base_y - rng.randint(2, 4) * self.tile_size
                tiles.append({
                    "rect": pygame.Rect(current_x, plat_y, self.tile_size, self.tile_size),
                    "type": "grass"
                })
            
            # ===== 怪物生成 (速度 >= 6) =====
            # 只在地面上生成怪物
            if current_speed >= 6 and is_ground and rng.random() < 0.2:
                monster_type = "red" if rng.random() < 0.5 else "blue"
                monster_speed = rng.uniform(2, 4)
                if monster_type == "blue":
                    monster_speed = -monster_speed # 蓝色怪物向左移动
                
                monsters.append({
                    "rect": pygame.Rect(current_x, last_y - 40, 40, 40),
                    "speed": monster_speed,
                    "type": monster_type,
                    "spawn_x": current_x,
                    "alive": True
                })

        self.chunks[chunk_index] = tiles
        self.monsters[chunk_index] = monsters
        self._rebuild_cache()

    # =====================
    # 世界更新
    # =====================
    def update(self, camera_x, current_speed):
        current_chunk_idx = int(camera_x // (CHUNK_TILES * self.tile_size))
        needs_rebuild = False

        # 加载视野内 chunk
        for i in range(current_chunk_idx - 1, current_chunk_idx + VISIBLE_CHUNKS):
            if i not in self.chunks:
                self.generate_chunk(i, current_speed)
                needs_rebuild = True

        # 卸载视野外 chunk
        to_remove = []
        for idx in self.chunks:
            if idx < current_chunk_idx - 2 or idx > current_chunk_idx + VISIBLE_CHUNKS + 1:
                to_remove.append(idx)

        if to_remove:
            for k in to_remove:
                del self.chunks[k]
                if k in self.monsters:
                    del self.monsters[k]
            needs_rebuild = True

        if needs_rebuild:
            self._rebuild_cache()
            
        # 更新怪物位置 (从左往右移动)
        for chunk_idx in self.monsters:
            for monster in self.monsters[chunk_idx]:
                monster["rect"].x += monster["speed"]

    # =====================
    # 怪物管理
    # =====================
    def kill_monster(self, monster_to_kill):
        for chunk_idx in self.monsters:
            if monster_to_kill in self.monsters[chunk_idx]:
                monster_to_kill["alive"] = False
                self.monsters[chunk_idx].remove(monster_to_kill)
                self._rebuild_cache()
                break

    # =====================
    # 缓存
    # =====================
    def _rebuild_cache(self):
        new_tiles = []
        new_monsters = []
        for idx in sorted(self.chunks.keys()):
            new_tiles.extend(self.chunks[idx])
            if idx in self.monsters:
                new_monsters.extend(self.monsters[idx])
        self.all_tiles_cache = new_tiles
        self.all_monsters_cache = new_monsters

    def get_tiles(self):
        return self.all_tiles_cache
        
    def get_monsters(self):
        return self.all_monsters_cache
