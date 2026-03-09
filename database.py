import sqlite3
import os

class Database:
    def __init__(self, db_path="data/game_data.db"):
        self.db_path = db_path
        # 确保数据目录存在
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.init_db()

    def init_db(self):
        """初始化数据库表结构"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_name TEXT NOT NULL,
                score INTEGER NOT NULL,
                map_type INTEGER NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()

    def save_score(self, player_name, score, map_type):
        """保存单次对局成绩"""
        if not player_name or score <= 0:
            return
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO scores (player_name, score, map_type)
            VALUES (?, ?, ?)
        ''', (player_name, score, map_type))
        conn.commit()
        conn.close()

    def get_top_scores(self, map_type, limit=10):
        """获取指定地图的前十名成绩"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT player_name, score, timestamp 
            FROM scores 
            WHERE map_type = ? 
            ORDER BY score DESC 
            LIMIT ?
        ''', (map_type, limit))
        results = cursor.fetchall()
        conn.close()
        
        # 转换为字典列表
        return [{"name": r[0], "score": r[1], "date": r[2]} for r in results]
