import sqlite3
import json
import urllib.request
import urllib.parse
import sys
from database import DB_FILE, SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, SUPABASE_ANON_KEY

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

HEADERS = {
    'apikey': SUPABASE_SERVICE_ROLE_KEY or SUPABASE_ANON_KEY,
    'Authorization': f'Bearer {SUPABASE_SERVICE_ROLE_KEY or SUPABASE_ANON_KEY}',
    'Content-Type': 'application/json',
    'Prefer': 'resolution=merge-duplicates'
}

def post_to_supabase(table, data):
    url = f"{SUPABASE_URL}/rest/v1/{table}"
    json_bytes = json.dumps(data, ensure_ascii=False).encode('utf-8')
    req = urllib.request.Request(url, data=json_bytes, headers=HEADERS, method='POST')
    try:
        with urllib.request.urlopen(req) as resp:
            return True
    except Exception as e:
        print(f"❌ Error posting to Supabase table {table}:", e)
        if hasattr(e, 'read'):
            print("Response:", e.read().decode('utf-8', errors='ignore'))
        return False

def sync_all():
    print("🚀 Bắt đầu đồng bộ dữ liệu từ SQLite local sang Supabase Cloud...")
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # 1. Sync Users
    cursor.execute("SELECT * FROM users")
    users = [dict(r) for r in cursor.fetchall()]
    if users:
        print(f"📦 Đang đẩy {len(users)} người dùng lên Supabase...")
        post_to_supabase('users', users)

    # 2. Sync Courses
    cursor.execute("SELECT * FROM courses")
    rows = cursor.fetchall()
    courses = []
    for r in rows:
        c = dict(r)
        c['is_combo'] = bool(c['is_combo'])
        if c.get('combo_features'):
            try:
                c['combo_features'] = json.loads(c['combo_features'])
            except:
                pass
        courses.append(c)
    
    if courses:
        print(f"📦 Đang đẩy {len(courses)} khóa học lên Supabase...")
        post_to_supabase('courses', courses)

    # 3. Sync Lessons
    cursor.execute("SELECT * FROM lessons")
    rows = cursor.fetchall()
    lessons = []
    for r in rows:
        l = dict(r)
        if l.get('content_json'):
            try:
                l['content_json'] = json.loads(l['content_json'])
            except:
                pass
        lessons.append(l)

    if lessons:
        print(f"📦 Đang đẩy {len(lessons)} bài học lên Supabase...")
        post_to_supabase('lessons', lessons)

    # 4. Sync Quizzes
    cursor.execute("SELECT * FROM quizzes")
    rows = cursor.fetchall()
    quizzes = []
    for r in rows:
        q = dict(r)
        if q.get('options_json'):
            try:
                q['options_json'] = json.loads(q['options_json'])
            except:
                pass
        quizzes.append(q)

    if quizzes:
        print(f"📦 Đang đẩy {len(quizzes)} câu hỏi trắc nghiệm lên Supabase...")
        post_to_supabase('quizzes', quizzes)

    print("✅ HOÀN THÀNH ĐỒNG BỘ DỮ LIỆU SANG SUPABASE!")

if __name__ == '__main__':
    sync_all()
