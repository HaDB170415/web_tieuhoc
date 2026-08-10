import http.server
import socketserver
import json
import sqlite3
import urllib.parse
import os
import sys

from database import DB_FILE, init_db, SUPABASE_URL, SUPABASE_ANON_KEY

PORT = 8080

class PrimarySchoolAPIHandler(http.server.SimpleHTTPRequestHandler):

    def get_db(self):
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row
        return conn

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS, PUT, DELETE')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()

    def send_json(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))

    def parse_json_body(self):
        content_length = int(self.headers.get('Content-Length', 0))
        if content_length == 0:
            return {}
        body = self.rfile.read(content_length).decode('utf-8')
        return json.loads(body)

    def do_GET(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        query_params = urllib.parse.parse_qs(parsed_url.query)

        # REST API Routes
        if path.startswith('/api/'):
            conn = self.get_db()
            cursor = conn.cursor()

            try:
                # 0. Supabase Config Endpoint
                if path == '/api/config':
                    return self.send_json({
                        "success": True,
                        "supabase": {
                            "url": SUPABASE_URL,
                            "anonKey": SUPABASE_ANON_KEY
                        }
                    })

                # 1. Auth Endpoint
                elif path == '/api/auth/me':
                    # Simulated auth state
                    user_id = query_params.get('user_id', ['1'])[0]
                    cursor.execute('SELECT id, username, name, role, grade, avatar FROM users WHERE id = ?', (user_id,))
                    user = cursor.fetchone()
                    if user:
                        return self.send_json({"success": True, "user": dict(user)})
                    return self.send_json({"error": "User not found"}, status=404)

                # 2. Content Controller: Courses Endpoint
                elif path == '/api/courses':
                    grade = query_params.get('grade', ['1'])[0]
                    subject = query_params.get('subject', ['Toán'])[0]

                    cursor.execute(
                        'SELECT * FROM courses WHERE grade = ? AND subject = ? ORDER BY is_combo DESC, id ASC',
                        (grade, subject)
                    )
                    rows = cursor.fetchall()
                    courses = []
                    for r in rows:
                        item = dict(r)
                        if item.get('combo_features'):
                            item['combo_features'] = json.loads(item['combo_features'])
                        courses.append(item)
                    return self.send_json({"success": True, "courses": courses})

                # Single Course Details & Lessons
                elif path.startswith('/api/courses/'):
                    course_id = path.split('/')[-1]
                    cursor.execute('SELECT * FROM courses WHERE id = ?', (course_id,))
                    course = cursor.fetchone()
                    if not course:
                        return self.send_json({"error": "Course not found"}, status=404)
                    
                    course_data = dict(course)
                    if course_data.get('combo_features'):
                        course_data['combo_features'] = json.loads(course_data['combo_features'])

                    cursor.execute('SELECT * FROM lessons WHERE course_id = ? ORDER BY id ASC', (course_id,))
                    lessons = [dict(l) for l in cursor.fetchall()]
                    for l in lessons:
                        if l.get('content_json'):
                            l['content_json'] = json.loads(l['content_json'])

                    return self.send_json({"success": True, "course": course_data, "lessons": lessons})

                # 3. Quiz & Game Engine: Question Bank
                elif path == '/api/quizzes':
                    grade = query_params.get('grade', ['1'])[0]
                    subject = query_params.get('subject', ['Toán'])[0]
                    course_id = query_params.get('course_id', [None])[0]

                    if course_id:
                        cursor.execute('SELECT * FROM quizzes WHERE course_id = ? LIMIT 20', (course_id,))
                    else:
                        cursor.execute('SELECT * FROM quizzes WHERE grade = ? AND subject = ? LIMIT 20', (grade, subject))
                    
                    quizzes = []
                    for q in cursor.fetchall():
                        item = dict(q)
                        item['options'] = json.loads(item['options_json'])
                        quizzes.append(item)

                    return self.send_json({"success": True, "quizzes": quizzes, "total": len(quizzes)})

                # Ngân hàng tất cả 100+ câu hỏi dành cho Giáo viên
                elif path == '/api/quiz/bank':
                    cursor.execute('SELECT * FROM quizzes ORDER BY grade ASC, id ASC')
                    quizzes = []
                    for q in cursor.fetchall():
                        item = dict(q)
                        item['options'] = json.loads(item['options_json'])
                        quizzes.append(item)
                    return self.send_json({"success": True, "quizzes": quizzes, "total_count": len(quizzes)})

                # 4. Feedback Service
                elif path == '/api/feedback/list':
                    role = query_params.get('role', ['student'])[0]
                    user_id = query_params.get('user_id', ['1'])[0]

                    if role == 'teacher':
                        cursor.execute('SELECT * FROM feedback ORDER BY id DESC')
                    else:
                        cursor.execute('SELECT * FROM feedback WHERE student_id = ? ORDER BY id DESC', (user_id,))

                    feedbacks = [dict(f) for f in cursor.fetchall()]
                    return self.send_json({"success": True, "feedback": feedbacks})

                # 5. Dashboard Statistics
                elif path == '/api/teacher/stats':
                    cursor.execute('SELECT COUNT(*) FROM users WHERE role = "student"')
                    total_students = cursor.fetchone()[0]

                    cursor.execute('SELECT COUNT(*) FROM quizzes')
                    total_quizzes = cursor.fetchone()[0]

                    cursor.execute('SELECT COUNT(*) FROM quiz_results')
                    total_results = cursor.fetchone()[0]

                    cursor.execute('SELECT COUNT(*) FROM feedback WHERE status = "Pending"')
                    pending_feedback = cursor.fetchone()[0]

                    return self.send_json({
                        "success": True,
                        "stats": {
                            "total_students": total_students,
                            "total_quizzes": total_quizzes,
                            "total_results": total_results,
                            "pending_feedback": pending_feedback
                        }
                    })

                else:
                    return self.send_json({"error": "Endpoint not found"}, status=404)

            finally:
                conn.close()

        # Static files fallback
        return super().do_GET()

    def do_POST(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path

        if path.startswith('/api/'):
            body = self.parse_json_body()
            conn = self.get_db()
            cursor = conn.cursor()

            try:
                # 1. Login & Auth Router
                if path == '/api/auth/login':
                    username = body.get('username')
                    password = body.get('password')

                    cursor.execute('SELECT id, username, name, role, grade, avatar FROM users WHERE username = ? AND password = ?', (username, password))
                    user = cursor.fetchone()
                    if user:
                        return self.send_json({"success": True, "user": dict(user)})
                    return self.send_json({"success": False, "message": "Sai tên đăng nhập hoặc mật khẩu!"}, status=401)

                # 2. Quiz Submission & Scoring Engine
                elif path == '/api/quiz/submit':
                    user_id = body.get('user_id', 1)
                    student_name = body.get('student_name', 'Học sinh')
                    answers = body.get('answers', []) # [{quiz_id, selected_index}]

                    correct_count = 0
                    results_detail = []

                    for ans in answers:
                        q_id = ans.get('quiz_id')
                        sel_idx = ans.get('selected_index')

                        cursor.execute('SELECT * FROM quizzes WHERE id = ?', (q_id,))
                        q = cursor.fetchone()
                        if q:
                            is_correct = (q['correct_index'] == sel_idx)
                            if is_correct:
                                correct_count += 1

                            score = 10 if is_correct else 0
                            cursor.execute(
                                'INSERT INTO quiz_results (user_id, student_name, quiz_id, selected_index, is_correct, score) VALUES (?, ?, ?, ?, ?, ?)',
                                (user_id, student_name, q_id, sel_idx, is_correct, score)
                            )
                            results_detail.append({
                                "quiz_id": q_id,
                                "question": q['question'],
                                "selected_index": sel_idx,
                                "correct_index": q['correct_index'],
                                "is_correct": is_correct,
                                "explanation": q['explanation']
                            })

                    conn.commit()
                    total_q = len(answers)
                    final_score = int((correct_count / total_q) * 100) if total_q > 0 else 0

                    return self.send_json({
                        "success": True,
                        "score": final_score,
                        "correct_count": correct_count,
                        "total": total_q,
                        "details": results_detail,
                        "badge": "⭐ Xuất sắc!" if final_score >= 80 else "👍 Cố gắng lên nhé!"
                    })

                # 3. AI Assistant Service ("Gia Sư AI Tiểu Học")
                elif path == '/api/ai/ask':
                    user_id = body.get('user_id', 1)
                    user_message = body.get('message', '')

                    # Primary school AI rule-based intelligent engine
                    response_text = self.generate_ai_tutor_response(user_message)

                    cursor.execute(
                        'INSERT INTO ai_chats (user_id, user_message, ai_response) VALUES (?, ?, ?)',
                        (user_id, user_message, response_text)
                    )
                    conn.commit()

                    return self.send_json({"success": True, "reply": response_text})

                # 4. Feedback Service: Send Feedback (Student)
                elif path == '/api/feedback/send':
                    student_id = body.get('student_id', 1)
                    student_name = body.get('student_name', 'Học sinh')
                    topic = body.get('topic', 'Thắc mắc chung')
                    content = body.get('content', '')

                    cursor.execute(
                        'INSERT INTO feedback (student_id, student_name, topic, content, status) VALUES (?, ?, ?, ?, "Pending")',
                        (student_id, student_name, topic, content)
                    )
                    conn.commit()
                    return self.send_json({"success": True, "message": "Đã gửi phản hồi tới Giáo viên thành công!"})

                # 5. Feedback Service: Reply Feedback (Teacher)
                elif path == '/api/feedback/reply':
                    feedback_id = body.get('feedback_id')
                    teacher_reply = body.get('teacher_reply')

                    cursor.execute(
                        'UPDATE feedback SET teacher_reply = ?, status = "Replied" WHERE id = ?',
                        (teacher_reply, feedback_id)
                    )
                    conn.commit()
                    return self.send_json({"success": True, "message": "Đã phản hồi học sinh thành công!"})

                # 6. Teacher Content Management: Add Question
                elif path == '/api/quiz/add':
                    subject = body.get('subject', 'Toán')
                    grade = int(body.get('grade', 1))
                    question = body.get('question')
                    options = body.get('options', [])
                    correct_index = int(body.get('correct_index', 0))
                    explanation = body.get('explanation', '')

                    cursor.execute(
                        'INSERT INTO quizzes (subject, grade, question, options_json, correct_index, explanation) VALUES (?, ?, ?, ?, ?, ?)',
                        (subject, grade, question, json.dumps(options, ensure_ascii=False), correct_index, explanation)
                    )
                    conn.commit()
                    return self.send_json({"success": True, "message": "Đã thêm câu hỏi mới vào Ngân hàng 100 câu!"})

                else:
                    return self.send_json({"error": "Endpoint not found"}, status=404)

            finally:
                conn.close()

    def generate_ai_tutor_response(self, user_msg):
        msg_lower = user_msg.lower()
        if 'cộng' in msg_lower or '+' in msg_lower:
            return "🤖 **Gia Sư AI Tiểu Học**: Đâu là phép cộng em cần giải đáp nè? Ví dụ: 5 + 3 = 8. Khi cộng hai số, em hãy giữ số lớn trong đầu và đếm tiến lên theo số nhỏ nhé! ✨"
        elif 'trừ' in msg_lower or '-' in msg_lower:
            return "🤖 **Gia Sư AI Tiểu Học**: Phép trừ là lấy bớt đi nè! Nếu em có 7 quả cam, em cho bạn 2 quả, em lấy 7 đếm lùi 2 nấc sẽ còn 5 quả cam (7 - 2 = 5) đó!"
        elif 'nhân' in msg_lower or 'x' in msg_lower or '*' in msg_lower:
            return "🤖 **Gia Sư AI Tiểu Học**: Phép nhân chính là phép cộng các số giống nhau! Ví dụ 3 x 4 nghĩa là 3 được lấy 4 lần: 3 + 3 + 3 + 3 = 12 đó em!"
        elif 'hình' in msg_lower or 'tam giác' in msg_lower or 'vuông' in msg_lower:
            return "🤖 **Gia Sư AI Tiểu Học**: 🔺 Hình tam giác có 3 đỉnh và 3 cạnh. 🟦 Hình vuông có 4 cạnh bằng nhau và 4 góc vuông! Em muốn đố thêm hình nào nữa không?"
        elif 'táo' in msg_lower or 'kẹo' in msg_lower or 'bi' in msg_lower:
            return "🤖 **Gia Sư AI Tiểu Học**: Bài toán có lời văn rất dễ! Em hãy xác định: 1. Đề bài cho gì? 2. Đề bài hỏi gì? 3. Chọn phép tính Cộng (thêm/tất cả) hay Trừ (bớt/còn lại) nhé!"
        else:
            return f"🤖 **Gia Sư AI Tiểu Học**: Chào em! Trợ lý AI Tiểu Học luôn sẵn sàng giúp em bài tập về '{user_msg}'. Em có thể gửi đề bài chi tiết hoặc hỏi các công thức Toán, Tiếng Việt Lớp 1-5 nhé! 🌟"

def run_server():
    init_db()
    handler = PrimarySchoolAPIHandler
    with socketserver.TCPServer(("", PORT), handler) as httpd:
        print("============================================================")
        print(f"Server Primary School Learning Platform running at:")
        print(f"   http://localhost:{PORT}")
        print("============================================================")
        httpd.serve_forever()

if __name__ == '__main__':
    run_server()
