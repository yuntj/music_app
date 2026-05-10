# app.py - 音乐推荐系统后端 (Flask框架)
import os
import sqlite3
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
# 为了兼容 g 变量，需要导入
from flask import g

app = Flask(__name__, static_folder='static', static_url_path='')
CORS(app)  # 允许跨域，方便前端独立运行
DATABASE = 'music_recommend.db'

# ---------- 数据库操作 ----------
def get_db():
    """获取数据库连接"""
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db_users():
    """初始化数据库表"""
    with app.app_context():
        db = get_db()
        cursor = db.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                age TEXT,
                gender TEXT,
                favorite_singer TEXT,
                music_rhythm TEXT,
                region TEXT,
                time_slot TEXT,
                mood TEXT,
                status TEXT,
                created_at TEXT
            )
        ''')
        db.commit()
        print("✅ 数据库初始化完成")


#歌曲库
def init_db_songs():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    # 创建歌曲表（主库）
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS songs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            artist TEXT NOT NULL,
            year INTEGER,
            region TEXT,
            genre TEXT,
            created_at TEXT
        )
    ''')

    # 创建推荐音乐库表（用户收藏/推荐的歌曲）
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS recommend_library (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            song_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            artist TEXT NOT NULL,
            year INTEGER,
            region TEXT,
            genre TEXT,
            added_at TEXT,
            note TEXT,
            FOREIGN KEY (song_id) REFERENCES songs (id)
        )
    ''')

    # 检查歌曲表是否已有数据
    cursor.execute('SELECT COUNT(*) FROM songs')
    count = cursor.fetchone()[0]

    if count == 0:
        # 插入100首真实流行歌曲
        songs = [
            # 大陆 - 流行 (20首)
            ("孤勇者", "陈奕迅", 2021, "大陆", "流行"),
            ("起风了", "周深", 2018, "大陆", "流行"),
            ("光年之外", "邓紫棋", 2016, "大陆", "流行"),
            ("少年", "梦然", 2019, "大陆", "流行"),
            ("飞鸟和蝉", "任然", 2020, "大陆", "流行"),
            ("错位时空", "艾辰", 2021, "大陆", "流行"),
            ("星辰大海", "黄霄雲", 2021, "大陆", "流行"),
            ("一路生花", "温奕心", 2021, "大陆", "流行"),
            ("大眠", "王心凌", 2018, "大陆", "流行"),
            ("泡沫", "邓紫棋", 2012, "大陆", "流行"),
            ("麻雀", "李荣浩", 2019, "大陆", "流行"),
            ("年少有为", "李荣浩", 2018, "大陆", "流行"),
            ("演员", "薛之谦", 2015, "大陆", "流行"),
            ("刚刚好", "薛之谦", 2016, "大陆", "流行"),
            ("认真的雪", "薛之谦", 2006, "大陆", "流行"),
            ("天空之外", "弦子", 2020, "大陆", "流行"),
            ("云与海", "阿YueYue", 2020, "大陆", "流行"),
            ("迷失幻境", "IN-K/王忻辰", 2020, "大陆", "流行"),
            ("踏山河", "七叔", 2020, "大陆", "古风"),
            ("半生雪", "七叔", 2021, "大陆", "古风"),
            # 大陆 - 民谣/摇滚 (10首)
            ("成都", "赵雷", 2016, "大陆", "民谣"),
            ("南山南", "马頔", 2014, "大陆", "民谣"),
            ("理想三旬", "陈鸿宇", 2015, "大陆", "民谣"),
            ("消愁", "毛不易", 2017, "大陆", "民谣"),
            ("借", "毛不易", 2017, "大陆", "民谣"),
            ("平凡之路", "朴树", 2014, "大陆", "摇滚"),
            ("蓝莲花", "许巍", 2002, "大陆", "摇滚"),
            ("夜空中最亮的星", "逃跑计划", 2011, "大陆", "摇滚"),
            ("追梦赤子心", "GALA", 2011, "大陆", "摇滚"),
            ("再见", "GALA", 2014, "大陆", "摇滚"),
            # 大陆 - 古风/说唱/电子 (10首)
            ("大鱼", "周深", 2016, "大陆", "古风"),
            ("左手指月", "萨顶顶", 2018, "大陆", "古风"),
            ("赤伶", "HITA", 2018, "大陆", "古风"),
            ("牵丝戏", "银临/Aki阿杰", 2015, "大陆", "古风"),
            ("野狼disco", "宝石Gem", 2019, "大陆", "说唱"),
            ("山河图", "宝石Gem", 2019, "大陆", "说唱"),
            ("经济舱", "刘聪/Kafe.Hu", 2020, "大陆", "说唱"),
            ("隆里电丝", "盛宇D-SHINE", 2022, "大陆", "说唱"),
            ("叹", "黄龄", 2021, "大陆", "电子"),
            ("溯", "CORSAK/MARiA", 2018, "大陆", "电子"),
            # 港澳台 (15首)
            ("稻香", "周杰伦", 2008, "港澳台", "流行"),
            ("告白气球", "周杰伦", 2016, "港澳台", "流行"),
            ("说好不哭", "周杰伦", 2019, "港澳台", "流行"),
            ("晴天", "周杰伦", 2003, "港澳台", "流行"),
            ("七里香", "周杰伦", 2004, "港澳台", "流行"),
            ("海阔天空", "Beyond", 1993, "港澳台", "摇滚"),
            ("光辉岁月", "Beyond", 1990, "港澳台", "摇滚"),
            ("恋爱ing", "五月天", 2005, "港澳台", "摇滚"),
            ("突然好想你", "五月天", 2008, "港澳台", "摇滚"),
            ("知足", "五月天", 2005, "港澳台", "流行"),
            ("小幸运", "田馥甄", 2015, "港澳台", "流行"),
            ("倒数", "邓紫棋", 2018, "港澳台", "流行"),
            ("想见你想见你想见你", "八三夭", 2019, "港澳台", "流行"),
            ("给你一瓶魔法药水", "告五人", 2022, "港澳台", "流行"),
            ("唯一", "告五人", 2020, "港澳台", "流行"),
            # 日本 (15首)
            ("Lemon", "米津玄师", 2018, "日本", "流行"),
            ("打上花火", "米津玄师/DAOKO", 2017, "日本", "流行"),
            ("红莲华", "LiSA", 2019, "日本", "动漫"),
            ("炎", "LiSA", 2020, "日本", "动漫"),
            ("Unravel", "TK from 凛として時雨", 2014, "日本", "摇滚"),
            ("残酷な天使のテーゼ", "高桥洋子", 1995, "日本", "动漫"),
            ("Only My Railgun", "fripSide", 2009, "日本", "电子"),
            ("青鸟", "生物股长", 2008, "日本", "动漫"),
            ("偶像", "YOASOBI", 2023, "日本", "流行"),
            # 英美 (20首)
            ("Shape of You", "Ed Sheeran", 2017, "英美", "流行"),
            ("Perfect", "Ed Sheeran", 2017, "英美", "流行"),
            ("Bad Guy", "Billie Eilish", 2019, "英美", "电子"),
            ("Lovely", "Billie Eilish/Khalid", 2018, "英美", "流行"),
            ("Someone Like You", "Adele", 2011, "英美", "流行"),
            ("Hello", "Adele", 2015, "英美", "流行"),
            ("Rolling in the Deep", "Adele", 2010, "英美", "摇滚"),
            ("Blinding Lights", "The Weeknd", 2019, "英美", "电子"),
            ("Save Your Tears", "The Weeknd", 2020, "英美", "流行"),
            ("Stay", "The Kid LAROI/Justin Bieber", 2021, "英美", "流行"),
            ("Levitating", "Dua Lipa", 2020, "英美", "电子"),
            ("New Rules", "Dua Lipa", 2017, "英美", "流行"),
            ("Dance Monkey", "Tones and I", 2019, "英美", "流行"),
            ("Senorita", "Shawn Mendes/Camila Cabello", 2019, "英美", "流行"),
            ("Havana", "Camila Cabello", 2017, "英美", "流行"),
            ("We Don't Talk Anymore", "Charlie Puth/Selena Gomez", 2016, "英美", "流行"),
            ("Attention", "Charlie Puth", 2017, "英美", "流行"),
            ("See You Again", "Wiz Khalifa/Charlie Puth", 2015, "英美", "说唱"),
            ("Counting Stars", "OneRepublic", 2013, "英美", "摇滚"),
            ("Viva La Vida", "Coldplay", 2008, "英美", "摇滚"),
            ("Flowers", "Miley Cyrus", 2023, "英美", "流行"),
            ("Cruel Summer", "Taylor Swift", 2019, "英美", "流行"),
        ]

        for song in songs:
            cursor.execute('''
                INSERT INTO songs (name, artist, year, region, genre, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (song[0], song[1], song[2], song[3], song[4], datetime.now().strftime('%Y-%m-%d %H:%M:%S')))

        conn.commit()
        print(f"✅ 已插入 {len(songs)} 首真实歌曲")

    conn.close()
    print("✅ 数据库初始化完成")





# ---------- API 路由 ----------
@app.route('/api/profiles', methods=['GET'])
def get_profiles():
    """获取所有用户画像"""
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT * FROM user_profiles ORDER BY id DESC')
    rows = cursor.fetchall()
    profiles = []
    for row in rows:
        profiles.append({
            'id': row['id'],
            'username': row['username'],
            'age': row['age'],
            'gender': row['gender'],
            'favorite_singer': row['favorite_singer'],
            'music_rhythm': row['music_rhythm'],
            'region': row['region'],
            'time_slot': row['time_slot'],
            'mood': row['mood'],
            'status': row['status'],
            'created_at': row['created_at']
        })
    return jsonify({'success': True, 'data': profiles, 'count': len(profiles)})

@app.route('/api/profiles', methods=['POST'])
def save_profile():
    """保存用户画像到数据库"""
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': '无效的数据格式'}), 400
    
    username = data.get('username', '').strip()
    if not username:
        return jsonify({'success': False, 'message': '用户名不能为空'}), 400
    
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''
        INSERT INTO user_profiles 
        (username, age, gender, favorite_singer, music_rhythm, region, time_slot, mood, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        username,
        data.get('age', ''),
        data.get('gender', ''),
        data.get('favorite_singer', ''),
        data.get('music_rhythm', ''),
        data.get('region', ''),
        data.get('time_slot', ''),
        data.get('mood', ''),
        data.get('status', ''),
        datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    ))
    db.commit()
    return jsonify({'success': True, 'message': f'用户 {username} 画像已保存', 'id': cursor.lastrowid})

@app.route('/api/profiles/<int:profile_id>', methods=['DELETE'])
def delete_profile(profile_id):
    """删除指定画像"""
    db = get_db()
    cursor = db.cursor()
    cursor.execute('DELETE FROM user_profiles WHERE id = ?', (profile_id,))
    db.commit()
    if cursor.rowcount > 0:
        return jsonify({'success': True, 'message': '删除成功'})
    return jsonify({'success': False, 'message': '用户不存在'}), 404

@app.route('/')
def serve_index():
    """提供前端页面（如果前端文件放在static目录下）"""
    return send_from_directory('static', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    """提供静态文件"""
    return send_from_directory('static', path)


#歌曲库路由
# ==================== API 路由 ====================

#获取用户画像
@app.route('/api/users', methods=['GET'])
def get_users():
    """获取所有用户画像"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT id, username, age, gender, favorite_singer, music_rhythm, region, time_slot, mood, status FROM user_profiles')
    rows = cursor.fetchall()
    conn.close()
    users = [{'id': r[0], 'username': r[1], 'age': r[2], 'gender': r[3], 'favorite_singer': r[4], 
              'music_rhythm': r[5], 'region': r[6], 'time_slot': r[7], 'mood': r[8], 'status': r[9]} for r in rows]
    return jsonify({'success': True, 'data': users})


@app.route('/api/user/<username>', methods=['GET'])
def get_user(username):
    """获取单个用户画像"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT username, age, gender, favorite_singer, music_rhythm, region, time_slot, mood, status FROM user_profiles WHERE username = ?', (username,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return jsonify({'success': True, 'user': {'username': row[0], 'age': row[1], 'gender': row[2], 
                       'favorite_singer': row[3], 'music_rhythm': row[4], 'region': row[5], 
                       'time_slot': row[6], 'mood': row[7], 'status': row[8]}})
    return jsonify({'success': False, 'message': '用户不存在'})


@app.route('/api/songs', methods=['GET'])
def get_songs():
    """获取歌曲列表，支持搜索和多项筛选"""
    conn = get_db()
    cursor = conn.cursor()

    keyword = request.args.get('keyword', '').strip()
    regions = request.args.getlist('region')
    genres = request.args.getlist('genre')
    year_min = request.args.get('year_min', type=int)
    year_max = request.args.get('year_max', type=int)
    sort_by = request.args.get('sort_by', 'default')
    sort_order = request.args.get('sort_order', 'asc')
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)

    query = "SELECT * FROM songs WHERE 1=1"
    params = []

    if keyword:
        query += " AND (name LIKE ? OR artist LIKE ?)"
        params.extend([f'%{keyword}%', f'%{keyword}%'])

    if regions:
        placeholders = ','.join(['?' for _ in regions])
        query += f" AND region IN ({placeholders})"
        params.extend(regions)

    if genres:
        placeholders = ','.join(['?' for _ in genres])
        query += f" AND genre IN ({placeholders})"
        params.extend(genres)

    if year_min:
        query += " AND year >= ?"
        params.append(year_min)
    if year_max:
        query += " AND year <= ?"
        params.append(year_max)

    if sort_by == 'name':
        query += " ORDER BY name"
    elif sort_by == 'artist':
        query += " ORDER BY artist"
    elif sort_by == 'year':
        query += " ORDER BY year"
    else:
        query += " ORDER BY id"

    if sort_order == 'desc' and sort_by != 'default':
        query += " DESC"

    count_query = query.replace("SELECT *", "SELECT COUNT(*)")
    cursor.execute(count_query, params)
    total = cursor.fetchone()[0]

    query += " LIMIT ? OFFSET ?"
    params.extend([page_size, (page - 1) * page_size])

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    songs = []
    for row in rows:
        songs.append({
            'id': row[0],
            'name': row[1],
            'artist': row[2],
            'year': row[3],
            'region': row[4],
            'genre': row[5]
        })

    return jsonify({
        'success': True,
        'data': songs,
        'total': total,
        'page': page,
        'page_size': page_size,
        'total_pages': (total + page_size - 1) // page_size
    })


@app.route('/api/recommend', methods=['GET'])
def get_recommend_library():
    """获取推荐音乐库"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, song_id, name, artist, year, region, genre, added_at, note 
        FROM recommend_library ORDER BY added_at DESC
    ''')
    rows = cursor.fetchall()
    conn.close()

    songs = []
    for row in rows:
        songs.append({
            'id': row[0],
            'song_id': row[1],
            'name': row[2],
            'artist': row[3],
            'year': row[4],
            'region': row[5],
            'genre': row[6],
            'added_at': row[7],
            'note': row[8]
        })
    return jsonify({'success': True, 'data': songs, 'count': len(songs)})


@app.route('/api/recommend', methods=['POST'])
def add_to_recommend():
    """添加歌曲到推荐音乐库"""
    data = request.get_json()
    song_id = data.get('song_id')
    note = data.get('note', '')

    conn = get_db()
    cursor = conn.cursor()

    # 检查是否已存在
    cursor.execute('SELECT id FROM recommend_library WHERE song_id = ?', (song_id,))
    if cursor.fetchone():
        conn.close()
        return jsonify({'success': False, 'message': '这首歌已在推荐库中'})

    # 获取歌曲信息
    cursor.execute('SELECT name, artist, year, region, genre FROM songs WHERE id = ?', (song_id,))
    song = cursor.fetchone()
    if not song:
        conn.close()
        return jsonify({'success': False, 'message': '歌曲不存在'})

    cursor.execute('''
        INSERT INTO recommend_library (song_id, name, artist, year, region, genre, added_at, note)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (song_id, song[0], song[1], song[2], song[3], song[4], datetime.now().strftime('%Y-%m-%d %H:%M:%S'), note))

    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': f'已添加《{song[0]}》到推荐库'})


@app.route('/api/recommend/<int:rec_id>', methods=['DELETE'])
def remove_from_recommend(rec_id):
    """从推荐音乐库移除歌曲"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM recommend_library WHERE id = ?', (rec_id,))
    conn.commit()
    affected = cursor.rowcount
    conn.close()

    if affected > 0:
        return jsonify({'success': True, 'message': '已从推荐库移除'})
    return jsonify({'success': False, 'message': '记录不存在'})


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """获取统计信息"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM songs")
    total_songs = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM recommend_library")
    total_recommend = cursor.fetchone()[0]
    cursor.execute("SELECT region, COUNT(*) FROM songs GROUP BY region")
    region_stats = dict(cursor.fetchall())
    cursor.execute("SELECT genre, COUNT(*) FROM songs GROUP BY genre")
    genre_stats = dict(cursor.fetchall())
    conn.close()
    return jsonify({
        'success': True,
        'total_songs': total_songs,
        'total_recommend': total_recommend,
        'region_stats': region_stats,
        'genre_stats': genre_stats
    })


@app.route('/api/options', methods=['GET'])
def get_options():
    """获取所有可选的筛选选项"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT region FROM songs ORDER BY region")
    regions = [row[0] for row in cursor.fetchall()]
    cursor.execute("SELECT DISTINCT genre FROM songs ORDER BY genre")
    genres = [row[0] for row in cursor.fetchall()]
    cursor.execute("SELECT MIN(year), MAX(year) FROM songs")
    year_min, year_max = cursor.fetchone()
    conn.close()
    return jsonify({
        'success': True,
        'regions': regions,
        'genres': genres,
        'year_min': year_min,
        'year_max': year_max
    })


@app.route('/delete', methods=['GET', 'POST'])
def delete_page():
    """一键删除数据库内容页面 - 按钮写在此路由中"""
    
    if request.method == 'POST':
        # 执行删除操作
        try:
            conn = sqlite3.connect(DATABASE)
            cursor = conn.cursor()
            
            # 获取删除前的数量
            cursor.execute('SELECT COUNT(*) FROM user_profiles')
            
            # 删除用户画像表所有数据
            cursor.execute('DELETE FROM user_profiles')
            users_deleted = cursor.rowcount
            
            # 重置自增ID
            cursor.execute("DELETE FROM sqlite_sequence WHERE name IN ('user_profiles')")
            
            conn.commit()
            conn.close()
            
            return f'''
            <html>
            <body>
                <h2>✅ 删除完成</h2>
                <p>已删除 {users_deleted} 个用户画像</p>
                <a href="/">返回首页</a>
            </body>
            </html>
            '''
            
        except Exception as e:
            return f'''
            <html>
            <body>
                <h2>❌ 删除失败</h2>
                <p>错误：{str(e)}</p>
                <a href="/delete">返回重试</a>
            </body>
            </html>
            '''
    
    # GET请求：显示删除确认页面（按钮写在这里）
    return '''
    <html>
    <body>
        
        <form method="POST">
            <button type="submit" onclick="return confirm('再次确认：确定要删除所有数据吗？')">
                一键删除用户画像数据
            </button>
        </form>
        
        <br>
        <a href="/">返回首页</a>
    </body>
    </html>
    '''



@app.route('/songs')
def serve_songs():
    return send_from_directory('static', 'songs.html')

@app.route('/code')
def code():
    return '''
from random import randint
n = int(input("请输入需要推荐的歌曲数量 n：
"))
result = []
# 规则1：优先推荐最喜爱的歌手
for song in music:
if song["artist"] == user["fav_artist"]:
result.append(song)
# 规则2：推荐相同风格的歌曲
if len(result) < n:
for song in music:
if song not in result and song["genre"] == user["fav_genre"]:
result.append(song)
if len(result) >= n:
break
# 规则3：随机补充歌曲
if len(result) < n:
cnt = n - len(result)
i = 0
while i < cnt:
idx = randint(0, len(music) - 1)
song = music[idx]
if song not in result:
result.append(song)
i += 1
# 输出结果
print("推荐结果：")
cnt = 1
for song in result[:n]:
print(str(cnt) + ". " + song['title'] + " - " + song['artist'] + " (" + song['genre'] + ")")
cnt += 1
'''
    


if __name__ == '__main__':
    init_db_users()
    init_db_songs()
    print("=" * 50)
    print("🎵 音乐推荐系统已启动")
    print("📀 数据库: SQLite (music_recommend.db)")
    print("🌐 访问地址: http://127.0.0.1:8000")
    print("📁 请将前端 index.html 放在 static 文件夹中")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=8000)