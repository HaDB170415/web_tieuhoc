import sqlite3
import json
import os

# Helper to load .env without external dependencies
def load_env():
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    k, v = line.split('=', 1)
                    os.environ[k.strip()] = v.strip()

load_env()

SUPABASE_URL = os.getenv('SUPABASE_URL', '')
SUPABASE_ANON_KEY = os.getenv('SUPABASE_ANON_KEY', '')
SUPABASE_SERVICE_ROLE_KEY = os.getenv('SUPABASE_SERVICE_ROLE_KEY', '')

DB_FILE = os.path.join(os.path.dirname(__file__), 'database.db')

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # 1. Users table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        name TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'student',
        grade INTEGER DEFAULT 1,
        avatar TEXT
    )
    ''')

    # 2. Courses table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS courses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        subject TEXT NOT NULL,
        grade INTEGER NOT NULL,
        title TEXT NOT NULL,
        description TEXT,
        video_count INTEGER DEFAULT 0,
        quiz_count INTEGER DEFAULT 0,
        exam_count INTEGER DEFAULT 0,
        is_combo BOOLEAN DEFAULT 0,
        combo_features TEXT,
        badge_text TEXT,
        image_url TEXT
    )
    ''')

    # 3. Lessons table (5-min Videos, Book Podcasts, Flashcard Decks)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS lessons (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_id INTEGER NOT NULL,
        lesson_type TEXT NOT NULL, -- 'video', 'podcast', 'flashcard'
        title TEXT NOT NULL,
        duration TEXT,
        media_url TEXT,
        content_json TEXT,
        FOREIGN KEY (course_id) REFERENCES courses (id)
    )
    ''')

    # 4. Quizzes table (Ngân hàng câu hỏi)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS quizzes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_id INTEGER,
        subject TEXT NOT NULL,
        grade INTEGER NOT NULL,
        question TEXT NOT NULL,
        options_json TEXT NOT NULL,
        correct_index INTEGER NOT NULL,
        explanation TEXT,
        difficulty TEXT DEFAULT 'Khá'
    )
    ''')

    # 5. Quiz Results table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS quiz_results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        student_name TEXT NOT NULL,
        quiz_id INTEGER NOT NULL,
        selected_index INTEGER NOT NULL,
        is_correct BOOLEAN NOT NULL,
        score INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (quiz_id) REFERENCES quizzes (id)
    )
    ''')

    # 6. AI Assistant Chat table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS ai_chats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        user_message TEXT NOT NULL,
        ai_response TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')

    # 7. Feedback table (Giữa Học sinh và Giáo viên)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS feedback (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        student_name TEXT NOT NULL,
        teacher_id INTEGER,
        topic TEXT NOT NULL,
        content TEXT NOT NULL,
        status TEXT DEFAULT 'Pending', -- 'Pending', 'Replied'
        teacher_reply TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    conn.commit()

    # Seed data if empty
    cursor.execute('SELECT COUNT(*) FROM users')
    if cursor.fetchone()[0] == 0:
        seed_data(cursor)
        conn.commit()

    conn.close()
    print("Database initialized successfully at:", DB_FILE)

def seed_data(cursor):
    # Seed default Users
    users = [
        ('hocsinh1', '123456', 'Nguyễn Văn An (Học sinh)', 'student', 1, '👧'),
        ('hocsinh2', '123456', 'Trần Thị Bình (Học sinh)', 'student', 1, '👦'),
        ('giaovien1', '123456', 'Cô Nguyễn Thị Mai (Giáo viên)', 'teacher', 1, '👩‍🏫'),
        ('admin', '123456', 'Quản trị viên Hệ thống', 'admin', 0, '👨‍💼')
    ]
    cursor.executemany('INSERT INTO users (username, password, name, role, grade, avatar) VALUES (?, ?, ?, ?, ?, ?)', users)

    # Seed Courses for Grade 1 - Math (Matching UI design mockup)
    # 1. Left Combo course (is_combo=1)
    cursor.execute('''
    INSERT INTO courses (subject, grade, title, description, video_count, quiz_count, exam_count, is_combo, combo_features, badge_text, image_url)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        'Toán', 1, 'Học Giỏi Toán Lớp 1',
        'Combo 3 khoá: Toán, Toán nâng cao, Toán IQ Singapore lớp 1 giúp các em phát triển tư duy toán học toàn diện và tối đa điểm số.',
        156, 780, 55, 1,
        json.dumps([
            'Nắm chắc kiến thức nền tảng và phát triển các năng lực cốt lõi của toán học.',
            'Phát triển tư duy logic và lập luận toán học.',
            'Vận dụng tốt kiến thức vào đời sống thực tiễn.'
        ], ensure_ascii=False),
        'COMBO TOÁN LỚP 1',
        'combo_math_1.png'
    ))

    # 3 Main right course cards matching the prompt image
    courses_g1 = [
        ('Toán', 1, 'Học Tốt Toán 1', 'Giúp các em nắm vững kiến thức nền tảng môn Toán lớp 1 theo chương trình SGK mới của Bộ GD - ĐT.', 57, 285, 20, 0, None, 'Cơ Bản', 'math_g1_1.png'),
        ('Toán', 1, 'Toán Nâng Cao 1', 'Giúp các em phát triển tư duy toán học, lập luận logic và phát triển não trái cho HS.', 43, 215, 15, 0, None, 'Nâng Cao', 'math_g1_2.png'),
        ('Toán', 1, 'Toán IQ Singapore 1', 'Phát triển tư duy và nâng cao chỉ số IQ cho trẻ theo phương pháp Singapore tiên tiến.', 56, 280, 20, 0, None, 'IQ Singapore', 'math_g1_3.png')
    ]

    # Seed Courses for Grade 2..5 (Math, Vietnamese, English)
    for g in range(2, 6):
        courses_g1.append(('Toán', g, f'Học Giỏi Toán Lớp {g}', f'Combo đầy đủ kiến thức Toán Lớp {g} theo SGK mới.', 150, 750, 50, 1, json.dumps([f'Học tốt Toán lớp {g}', 'Rèn tư duy logic', 'Luyện đề thi học kỳ'], ensure_ascii=False), f'COMBO LỚP {g}', f'math_g{g}_combo.png'))
        courses_g1.append(('Toán', g, f'Học Tốt Toán {g}', f'Kiến thức nền tảng Toán Lớp {g}.', 50 + g*2, 250 + g*10, 20, 0, None, 'Cơ Bản', f'math_g{g}_1.png'))
        courses_g1.append(('Toán', g, f'Toán Nâng Cao {g}', f'Dành cho học sinh giỏi môn Toán Lớp {g}.', 40 + g*2, 200 + g*10, 15, 0, None, 'Nâng Cao', f'math_g{g}_2.png'))
        courses_g1.append(('Toán', g, f'Toán IQ & Olympic {g}', f'Ôn thi học sinh giỏi và toán Olympic Lớp {g}.', 50 + g*2, 260 + g*10, 20, 0, None, 'IQ Singapore', f'math_g{g}_3.png'))

    # Add Tiếng Việt & Tiếng Anh
    for g in range(1, 6):
        courses_g1.append(('Tiếng Việt', g, f'Tiếng Việt Lớp {g}', f'Đọc hiểu, chính tả, tập làm văn và mở rộng vốn từ Lớp {g}.', 60, 300, 20, 0, None, 'Tiếng Việt', f'tv_g{g}.png'))
        courses_g1.append(('Tiếng Anh', g, f'English Primary Grade {g}', f'Tiếng Anh giao tiếp và từ vựng chuẩn tiểu học Lớp {g}.', 50, 250, 15, 0, None, 'Tiếng Anh', f'en_g{g}.png'))

    cursor.executemany('''
    INSERT INTO courses (subject, grade, title, description, video_count, quiz_count, exam_count, is_combo, combo_features, badge_text, image_url)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', courses_g1)

    # Seed Lessons (5-min Videos, Book Podcasts, Flashcard Decks)
    lessons = [
        # Course 2: Học Tốt Toán 1
        (2, 'video', 'Bài 1: Các số từ 0 đến 10 (Video 5 phút)', '5:00', 'https://www.w3schools.com/html/mov_bbb.mp4', json.dumps({"description": "Video 5 phút cô đọng kiến thức nhận biết, đếm và so sánh các số từ 0 đến 10."})),
        (2, 'video', 'Bài 2: Phép cộng trong phạm vi 10 (Video 5 phút)', '5:00', 'https://www.w3schools.com/html/mov_bbb.mp4', json.dumps({"description": "Hướng dẫn sử dụng ngón tay và hình khối để cộng các số."})),
        (2, 'podcast', 'Podcast Trang Sách: Câu chuyện bài toán 5 quả táo', '3:45', 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3', json.dumps({"transcript": "Chào các em nhỏ! Hôm nay chúng mình cùng nghe câu chuyện vui về bạn Thỏ và 5 quả táo chín đỏ nhé..."})),
        (2, 'flashcard', 'Bộ Flashcard: Hình Học Cơ Bản (Hình Tròn, Vuông, Tam Giác)', 'Lớp 1', None, json.dumps({
            "cards": [
                {"front": "🔵 Dynamic Card: Hình gì đây?", "back": "Hình Tròn - Không có góc, lăn được!"},
                {"front": "🟦 Dynamic Card: Hình gì đây?", "back": "Hình Vuông - Có 4 cạnh bằng nhau!"},
                {"front": "🔺 Dynamic Card: Hình gì đây?", "back": "Hình Tam Giác - Có 3 đỉnh và 3 cạnh!"},
                {"front": "⭐ Dynamic Card: Hình gì đây?", "back": "Hình Ngôi Sao - 5 cánh lung linh!"}
            ]
        }))
    ]
    cursor.executemany('INSERT INTO lessons (course_id, lesson_type, title, duration, media_url, content_json) VALUES (?, ?, ?, ?, ?, ?)', lessons)

    # Seed 100+ Question Bank for Quiz & Game Engine
    quiz_bank = []
    import random
    random.seed(42)

    # Generate Grade 1 Math questions (1-35)
    for i in range(1, 36):
        a = random.randint(1, 9)
        b = random.randint(1, 9)
        c = a + b
        q_type = i % 4
        if q_type == 0:
            q_text = f"Câu {i}: Có {a} quả cam, mẹ mua thêm {b} quả cam. Hỏi có tất cả bao nhiêu quả cam?"
            ans = a + b
            options = [str(ans), str(ans + 1), str(abs(ans - 2)), str(ans + 3)]
        elif q_type == 1:
            q_text = f"Câu {i}: Điền số thích hợp vào ô trống: {a} + ... = {c}"
            ans = b
            options = [str(ans + 1), str(ans), str(max(0, ans - 1)), str(ans + 2)]
        elif q_type == 2:
            s1, s2, s3 = random.randint(1, 20), random.randint(1, 20), random.randint(1, 20)
            q_text = f"Câu {i}: Số lớn nhất trong dãy số ({s1}, {s2}, {s3}) là:"
            ans = max(s1, s2, s3)
            options = [str(s1), str(s2), str(s3), str(ans)]
        else:
            q_text = f"Câu {i}: Hình tam giác có bao nhiêu đỉnh và bao nhiêu cạnh?"
            ans_str = "3 đỉnh và 3 cạnh"
            options = ["4 đỉnh và 4 cạnh", "3 đỉnh và 3 cạnh", "Không có đỉnh nào", "5 đỉnh và 5 cạnh"]

        random.shuffle(options)
        if q_type == 3:
            c_idx = options.index("3 đỉnh và 3 cạnh")
        else:
            c_idx = options.index(str(ans))

        quiz_bank.append((2, 'Toán', 1, q_text, json.dumps(options, ensure_ascii=False), c_idx, "Áp dụng quy tắc tính toán chuẩn SGK Lớp 1.", "Dễ"))

    # Generate Grade 2-5 Math questions (36-75)
    for i in range(36, 76):
        grade = (i % 4) + 2
        a = random.randint(10, 50)
        b = random.randint(2, 9)
        if i % 3 == 0:
            q_text = f"Câu {i} (Lớp {grade}): Kết quả của phép nhân {a} × {b} là:"
            ans = a * b
            options = [str(ans), str(ans + 10), str(ans - 5), str(ans + 2)]
        elif i % 3 == 1:
            q_text = f"Câu {i} (Lớp {grade}): Một hình chữ nhật có chiều dài {a}cm, chiều rộng {b}cm. Chu vi hình chữ nhật là:"
            ans = (a + b) * 2
            options = [str(a * b), str(ans), str(a + b), str(ans + 4)]
        else:
            q_text = f"Câu {i} (Lớp {grade}): Trung bình cộng của các số {a}, {a+4}, {a+8} là bao nhiêu?"
            ans = a + 4
            options = [str(a), str(a + 2), str(ans), str(a + 8)]

        random.shuffle(options)
        c_idx = options.index(str(ans))
        quiz_bank.append((None, 'Toán', grade, q_text, json.dumps(options, ensure_ascii=False), c_idx, f"Phương pháp giải bài toán Lớp {grade}.", "Trung Bình"))

    # Generate Vietnamese & Science questions (76-108) to exceed 100 Total Questions
    tv_questions = [
        ("Từ nào sau đây viết đúng chính tả?", ["Xinh xắn", "Sinh xắn", "Xinh sắn", "Sinh sắn"], 0, "Từ đúng chính tả là 'Xinh xắn'."),
        ("Trong câu 'Chú chim hót véo von trên cành cây', từ nào là từ chỉ hoạt động?", ["Chú chim", "Hót", "Véo von", "Cành cây"], 1, "'Hót' là từ chỉ hoạt động của con chim."),
        ("Dấu câu nào dùng để kết thúc câu hỏi?", ["Dấu chấm", "Dấu hỏi chấm (?)", "Dấu cảm (!)", "Dấu phẩy (,)"], 1, "Câu hỏi sử dụng dấu hỏi chấm (?) cuối câu."),
        ("Biển báo có hình tròn viền đỏ, nền trắng là nhóm biển báo gì?", ["Biển cấm", "Biển hiệu lệnh", "Biển chỉ dẫn", "Biển nguy hiểm"], 0, "Viền đỏ nền trắng là đặc trưng của biển báo cấm."),
        ("Cơ quan nào trong cơ thể con người phụ trách hô hấp?", ["Phổi", "Tim", "Dạ dày", "Gan"], 0, "Phổi là cơ quan chính trong hệ hô hấp.")
    ]

    for idx, (q, opts, c_idx, exp) in enumerate(tv_questions, start=76):
        for g in range(1, 6):
            q_title = f"Câu {idx + (g-1)*6}: [Tiếng Việt/Tự Nhiên Lớp {g}] {q}"
            quiz_bank.append((None, 'Tiếng Việt', g, q_title, json.dumps(opts, ensure_ascii=False), c_idx, exp, "Nâng Cao"))

    cursor.executemany('''
    INSERT INTO quizzes (course_id, subject, grade, question, options_json, correct_index, explanation, difficulty)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', quiz_bank)

    # Seed Sample Feedback
    feedbacks = [
        (1, 'Nguyễn Văn An (Học sinh)', 3, 'Thắc mắc bài tập Toán Lớp 1', 'Thưa cô, em chưa hiểu bài toán 5 quả táo ở phần podcast. Cô giải thích lại giúp em ạ!', 'Replied', 'Chào An! Em hãy tưởng tượng em có 3 quả táo, cô cho thêm 2 quả nữa. 3 + 2 = 5 quả táo em nhé!', '2026-08-07 08:00:00'),
        (2, 'Trần Thị Bình (Học sinh)', 3, 'Gợi ý bài giảng hình học', 'Thưa cô, em muốn học thêm nhiều câu hỏi Flashcard hình khối ạ!', 'Pending', None, '2026-08-07 08:15:00')
    ]
    cursor.executemany('''
    INSERT INTO feedback (student_id, student_name, teacher_id, topic, content, status, teacher_reply, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', feedbacks)

if __name__ == '__main__':
    init_db()
