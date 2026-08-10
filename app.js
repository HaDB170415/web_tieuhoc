// Application State
let appState = {
  currentUser: { id: 1, username: 'hocsinh1', name: 'Nguyễn Văn An (Học sinh)', role: 'student', grade: 1, avatar: '👧' },
  activeGrade: 1,
  activeSubject: 'Toán',
  courses: [],
  currentCourse: null,
  activeModalTab: 'video',
  quizQuestions: [],
  currentQuizIndex: 0,
  userAnswers: []
};

// API Base URL (tự động chuyển sang http://localhost:8080/api nếu mở file:// hoặc port khác)
let API_BASE = '/api';
if (window.location.protocol === 'file:' || (window.location.port && window.location.port !== '8080')) {
  API_BASE = 'http://localhost:8080/api';
}

// Initialize App
document.addEventListener('DOMContentLoaded', () => {
  loadCourses();
});

// Role Switcher Handler (Auth Guard & Router)
function switchRole(role) {
  document.querySelectorAll('.role-btn').forEach(btn => btn.classList.remove('active'));
  document.getElementById(`role-btn-${role}`).classList.add('active');

  const studentWorkspace = document.getElementById('student-view-workspace');
  const teacherWorkspace = document.getElementById('teacher-view-workspace');

  if (role === 'student') {
    appState.currentUser = { id: 1, username: 'hocsinh1', name: 'Nguyễn Văn An (Học sinh)', role: 'student', grade: appState.activeGrade, avatar: '👧' };
    studentWorkspace.style.display = 'block';
    teacherWorkspace.style.display = 'none';
  } else if (role === 'teacher') {
    appState.currentUser = { id: 3, username: 'giaovien1', name: 'Cô Nguyễn Thị Mai (Giáo viên)', role: 'teacher', grade: 1, avatar: '👩‍🏫' };
    studentWorkspace.style.display = 'none';
    teacherWorkspace.style.display = 'block';
    loadTeacherDashboard();
  } else if (role === 'admin') {
    appState.currentUser = { id: 4, username: 'admin', name: 'Quản trị viên Hệ thống', role: 'admin', grade: 0, avatar: '👨‍💼' };
    studentWorkspace.style.display = 'none';
    teacherWorkspace.style.display = 'block';
    loadTeacherDashboard();
  }

  document.getElementById('user-avatar').innerText = appState.currentUser.avatar;
  document.getElementById('user-display-name').innerText = appState.currentUser.name;
}

// Select Grade (1..5)
function selectGrade(grade, element) {
  appState.activeGrade = grade;
  document.querySelectorAll('.grade-pill').forEach(pill => pill.classList.remove('active'));
  element.classList.add('active');

  // Update header text if subject is Math
  const subjectHeading = document.getElementById('current-subject-heading');
  subjectHeading.innerText = appState.activeSubject;

  loadCourses();
}

// Select Subject (Toán, Tiếng Việt, Tiếng Anh)
function selectSubject(subject, element) {
  appState.activeSubject = subject;
  document.querySelectorAll('.subject-tab').forEach(tab => tab.classList.remove('active'));
  element.classList.add('active');

  document.getElementById('current-subject-heading').innerText = subject;
  loadCourses();
}

function scrollToCourses() {
  document.getElementById('courses-section').scrollIntoView({ behavior: 'smooth' });
}

// Fallback Data Generator
function getFallbackCourses(grade, subject) {
  return [
    {
      id: 1,
      subject: subject,
      grade: grade,
      title: `COMBO TOÀN DIỆN ${subject.toUpperCase()} LỚP ${grade}`,
      description: `Bộ giải pháp học ${subject} toàn diện Lớp ${grade} dành cho học sinh chuẩn kiến thức Bộ GD&ĐT`,
      video_count: 36,
      quiz_count: 100,
      exam_count: 10,
      is_combo: true,
      combo_features: [
        `Đầy đủ 36 tuần học ${subject} Lớp ${grade}`,
        "Ngân hàng 100+ bài tập trắc nghiệm IQ",
        "Gia sư AI hỗ trợ giải bài tập 24/7",
        "Báo cáo tiến độ cho Phụ huynh & Giáo viên"
      ],
      badge_text: "HOTTEST 2026",
      image_url: "https://images.unsplash.com/photo-1596495578065-6e0763fa1178?w=500"
    },
    {
      id: 2,
      subject: subject,
      grade: grade,
      title: `${subject} Lập Luận & Tư Duy Lớp ${grade}`,
      description: `Phát triển tư duy logic và kỹ năng giải bài tập chuyên sâu Lớp ${grade}`,
      video_count: 12,
      quiz_count: 30,
      exam_count: 3,
      is_combo: false,
      badge_text: "NÂNG CAO",
      image_url: "https://images.unsplash.com/photo-1509228468518-180dd4864904?w=500"
    },
    {
      id: 3,
      subject: subject,
      grade: grade,
      title: `${subject} Chuyên Đề Trọng Tâm Lớp ${grade}`,
      description: `Thành thạo các chủ đề kiến thức nền tảng & nâng cao Lớp ${grade}`,
      video_count: 10,
      quiz_count: 25,
      exam_count: 2,
      is_combo: false,
      badge_text: "CHUYÊN ĐỀ",
      image_url: "https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=500"
    },
    {
      id: 4,
      subject: subject,
      grade: grade,
      title: `Luyện Đề Thi Học Kỳ ${subject} Lớp ${grade}`,
      description: `Tổng hợp 10 bộ đề thi kiểm tra học kỳ I, II kèm lời giải chi tiết`,
      video_count: 14,
      quiz_count: 45,
      exam_count: 5,
      is_combo: false,
      badge_text: "LUYỆN ĐỀ",
      image_url: "https://images.unsplash.com/photo-1434030216411-0b793f4b4173?w=500"
    }
  ];
}

// Load Courses (1. Supabase Cloud -> 2. Local Python API -> 3. Fallback Data)
async function loadCourses() {
  const container = document.getElementById('courses-grid-container');
  container.innerHTML = '<div style="grid-column: 1/-1; text-align: center; padding: 40px;">⏳ Đang tải khóa học từ Supabase...</div>';

  let courses = null;

  // 1. Fetch directly from Supabase Cloud
  if (window.supabaseClient) {
    try {
      const { data, error } = await window.supabaseClient
        .from('courses')
        .select('*')
        .eq('grade', appState.activeGrade)
        .eq('subject', appState.activeSubject)
        .order('is_combo', { ascending: false })
        .order('id', { ascending: true });

      if (!error && data && data.length > 0) {
        courses = data;
        console.log('✅ Loaded courses directly from Supabase Cloud:', courses.length);
      }
    } catch (sbErr) {
      console.warn('Supabase query warning:', sbErr);
    }
  }

  // 2. Fetch from Python Backend API
  if (!courses) {
    try {
      const res = await fetch(`${API_BASE}/courses?grade=${appState.activeGrade}&subject=${encodeURIComponent(appState.activeSubject)}`);
      const contentType = res.headers.get('content-type') || '';
      if (res.ok && contentType.includes('application/json')) {
        const data = await res.json();
        if (data.success && data.courses && data.courses.length > 0) {
          courses = data.courses;
        }
      }
    } catch (apiErr) {
      console.warn('Local API warning:', apiErr);
    }
  }

  // 3. Built-in Fallback Data (Guarantees interface NEVER crashes)
  if (!courses || courses.length === 0) {
    courses = getFallbackCourses(appState.activeGrade, appState.activeSubject);
  }

  appState.courses = courses;
  renderCoursesGrid(courses);
}

// Render Course Cards (Left Combo Banner + Right 3 Cards Grid - Matching Image 2 Layout)
function renderCoursesGrid(courses) {
  const container = document.getElementById('courses-grid-container');
  container.innerHTML = '';

  const comboCourse = courses.find(c => c.is_combo) || courses[0];
  const regularCourses = courses.filter(c => !c.is_combo).slice(0, 3);

  // 1. Left Combo Highlight Card (Exact design matching Image 2)
  const featuresListHTML = (comboCourse.combo_features || [])
    .map(f => `<li><span class="check-icon">✓</span> <span>${f}</span></li>`)
    .join('');

  const leftComboHTML = `
    <div class="combo-highlight-card">
      <div>
        <div class="combo-top-graphic">
          <div class="combo-graphic-content">
            <span class="bubble-tag">Math</span>
            <span class="bubble-tag" style="background:#fff3e0; color:#f37021;">IQ Math</span>
            <span class="bubble-tag" style="background:#eefbe7; color:#28a745;">Math+</span>
          </div>
          <div style="margin-top: 8px;">
            <span class="mascot-avatar">👶</span>
          </div>
        </div>

        <h3 class="combo-title">${comboCourse.title}</h3>
        <p class="combo-desc">${comboCourse.description}</p>

        <ul class="combo-features-list">
          ${featuresListHTML}
        </ul>
      </div>

      <button class="btn-combo-action" onclick="openLearningModal(${comboCourse.id})">
        XEM COMBO ⟫
      </button>
    </div>
  `;

  // 2. Right 3 Course Cards Container
  const rightCardsHTML = regularCourses.map((c, index) => {
    let svgGraphic = getCourseSvgGraphic(index, c.title);

    return `
      <div class="course-card">
        <div class="course-thumbnail-box">
          ${svgGraphic}
        </div>

        <div class="course-card-content">
          <h4 class="course-card-title">${c.title}</h4>
          <p class="course-card-desc">${c.description}</p>

          <div class="course-stats-list">
            <div class="course-stat-item">
              <span class="stat-icon">▶</span>
              <span>${c.video_count} video bài giảng</span>
            </div>
            <div class="course-stat-item">
              <span class="stat-icon">❓</span>
              <span>${c.quiz_count} câu hỏi luyện tập</span>
            </div>
            <div class="course-stat-item">
              <span class="stat-icon">📋</span>
              <span>${c.exam_count} đề thi ôn tập</span>
            </div>
          </div>

          <button class="btn-card-action" onclick="openLearningModal(${c.id})">
            XEM THÊM ⟫
          </button>
        </div>
      </div>
    `;
  }).join('');

  container.innerHTML = `
    ${leftComboHTML}
    <div class="course-cards-container">
      ${rightCardsHTML}
    </div>
  `;
}

// Generate Custom Dynamic SVG Graphic matching Image 2 Mockup
function getCourseSvgGraphic(index, title) {
  if (index === 0) {
    // Colorful numbers 1, 2, 3 graphic
    return `
      <svg width="100%" height="100%" viewBox="0 0 300 180" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <linearGradient id="bg1" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#00f2fe"/>
            <stop offset="100%" stop-color="#4facfe"/>
          </linearGradient>
        </defs>
        <rect width="100%" height="100%" fill="url(#bg1)"/>
        <!-- Soft clouds -->
        <ellipse cx="80" cy="110" rx="60" ry="35" fill="white" opacity="0.9"/>
        <ellipse cx="140" cy="100" rx="70" ry="40" fill="white" opacity="0.95"/>
        <ellipse cx="210" cy="120" rx="50" ry="30" fill="white" opacity="0.9"/>
        
        <!-- Number circles -->
        <circle cx="105" cy="85" r="22" fill="#ff4757"/>
        <text x="105" y="93" font-size="24" font-weight="900" fill="white" text-anchor="middle">3</text>

        <circle cx="160" cy="70" r="26" fill="#ffa502"/>
        <text x="160" y="79" font-size="28" font-weight="900" fill="white" text-anchor="middle">1</text>

        <circle cx="215" cy="95" r="22" fill="#70a1ff"/>
        <text x="215" y="103" font-size="24" font-weight="900" fill="white" text-anchor="middle">2</text>

        <rect x="235" y="25" width="40" height="40" rx="10" fill="#0056b3"/>
        <text x="255" y="52" font-size="22" font-weight="900" fill="white" text-anchor="middle">1</text>
      </svg>
    `;
  } else if (index === 1) {
    // MATH+ logo & student mascot
    return `
      <svg width="100%" height="100%" viewBox="0 0 300 180" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <linearGradient id="bg2" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#38ef7d"/>
            <stop offset="100%" stop-color="#11998e"/>
          </linearGradient>
        </defs>
        <rect width="100%" height="100%" fill="url(#bg2)"/>
        <!-- Sunburst rays -->
        <polygon points="150,90 20,-10 40,-10" fill="rgba(255,255,255,0.15)"/>
        <polygon points="150,90 280,-10 300,-10" fill="rgba(255,255,255,0.15)"/>
        
        <!-- MATH+ Text -->
        <text x="150" y="65" font-size="34" font-weight="900" fill="#ffffff" text-anchor="middle" letter-spacing="2">MATH<tspan fill="#ffda79">+</tspan></text>

        <!-- Grade 1 Badge -->
        <circle cx="240" cy="115" r="24" fill="#ffda79"/>
        <text x="240" y="124" font-size="26" font-weight="900" fill="#333" text-anchor="middle">1</text>

        <!-- Student Icon -->
        <text x="150" y="145" font-size="48" text-anchor="middle">👦</text>
      </svg>
    `;
  } else {
    // Singapore Math IQ
    return `
      <svg width="100%" height="100%" viewBox="0 0 300 180" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <linearGradient id="bg3" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#651fff"/>
            <stop offset="100%" stop-color="#8e24aa"/>
          </linearGradient>
        </defs>
        <rect width="100%" height="100%" fill="url(#bg3)"/>
        
        <text x="40" y="60" font-size="16" font-weight="800" fill="#ffffff">Singapore</text>
        <text x="40" y="105" font-size="36" font-weight="900" fill="#ffffff">Math</text>

        <circle cx="240" cy="75" r="26" fill="#ff3d00"/>
        <text x="240" y="85" font-size="30" font-weight="900" fill="white" text-anchor="middle">1</text>

        <!-- Puzzle icon -->
        <text x="200" y="145" font-size="45">🧩</text>
      </svg>
    `;
  }
}

// Open Learning Workspace Modal
async function openLearningModal(courseId) {
  const modal = document.getElementById('learning-modal');
  modal.classList.add('open');

  try {
    const res = await fetch(`${API_BASE}/courses/${courseId}`);
    const data = await res.json();

    if (data.success) {
      appState.currentCourse = data.course;
      appState.currentLessons = data.lessons;

      document.getElementById('modal-course-title').innerText = `${data.course.title} (Lớp ${data.course.grade})`;
      switchModalTab('video');
    }
  } catch (err) {
    alert("Không thể tải thông tin khóa học: " + err.message);
  }
}

function closeLearningModal() {
  document.getElementById('learning-modal').classList.remove('open');
}

// Switch Tabs inside Modal Workspace
function switchModalTab(tabName) {
  appState.activeModalTab = tabName;
  document.querySelectorAll('.modal-tab-item').forEach(t => t.classList.remove('active'));
  document.getElementById(`mtab-${tabName}`).classList.add('active');

  const contentArea = document.getElementById('modal-content-area');

  if (tabName === 'video') {
    renderVideoTab(contentArea);
  } else if (tabName === 'podcast') {
    renderPodcastTab(contentArea);
  } else if (tabName === 'flashcard') {
    renderFlashcardTab(contentArea);
  } else if (tabName === 'quiz') {
    loadQuizSession(contentArea);
  } else if (tabName === 'feedback') {
    renderFeedbackTab(contentArea);
  }
}

// Render Video 5-Minute Tab
function renderVideoTab(container) {
  const videoLessons = (appState.currentLessons || []).filter(l => l.lesson_type === 'video');

  if (videoLessons.length === 0) {
    container.innerHTML = '<p>Chưa có bài giảng video 5 phút cho khóa học này.</p>';
    return;
  }

  const firstLesson = videoLessons[0];
  const playlistHTML = videoLessons.map((l, idx) => `
    <div style="padding: 10px; border-bottom: 1px solid #eee; cursor: pointer; display: flex; gap: 10px; align-items: center;" onclick="playVideo('${l.media_url}', '${l.title}')">
      <span style="background: #0d71f6; color: white; border-radius: 50%; width: 24px; height: 24px; display: flex; align-items: center; justify-content: center; font-size: 0.8rem;">${idx + 1}</span>
      <div>
        <div style="font-weight: 700; font-size: 0.95rem;">${l.title}</div>
        <div style="font-size: 0.8rem; color: #777;">Thời lượng: ${l.duration}</div>
      </div>
    </div>
  `).join('');

  container.innerHTML = `
    <div style="display: grid; grid-template-columns: 2fr 1fr; gap: 20px;">
      <div>
        <video id="main-video-player" controls style="width: 100%; border-radius: 12px; background: black;">
          <source src="${firstLesson.media_url}" type="video/mp4">
          Trình duyệt của bạn không hỗ trợ xem video.
        </video>
        <h4 id="video-title" style="margin-top: 12px; font-weight: 800;">${firstLesson.title}</h4>
        <p style="font-size: 0.9rem; color: #555; margin-top: 6px;">Video 5 phút cô đọng kiến thức theo chuẩn sơ đồ tư duy.</p>
      </div>

      <div style="background: #f8fafc; border-radius: 12px; padding: 12px; border: 1px solid #e2e8f0; height: 360px; overflow-y: auto;">
        <h4 style="font-weight: 800; margin-bottom: 10px;">📋 Danh sách bài giảng</h4>
        ${playlistHTML}
      </div>
    </div>
  `;
}

function playVideo(url, title) {
  const player = document.getElementById('main-video-player');
  player.src = url;
  player.play();
  document.getElementById('video-title').innerText = title;
}

// Render Podcast Book Tab
function renderPodcastTab(container) {
  const podcastLessons = (appState.currentLessons || []).filter(l => l.lesson_type === 'podcast');

  if (podcastLessons.length === 0) {
    container.innerHTML = '<p>Chưa có Podcast trang sách cho khóa học này.</p>';
    return;
  }

  const podcast = podcastLessons[0];
  const transcript = podcast.content_json?.transcript || "Nội dung podcast đang được cập nhật...";

  container.innerHTML = `
    <div style="background: #f0f7ff; border-radius: 16px; padding: 24px; text-align: center;">
      <div style="font-size: 3rem; margin-bottom: 10px;">🎙️</div>
      <h3 style="font-weight: 800; color: #0d71f6;">${podcast.title}</h3>
      <p style="font-size: 0.9rem; color: #666; margin-bottom: 20px;">Lắng nghe câu chuyện bài giảng và lời cô giáo truyền cảm hứng</p>

      <audio controls style="width: 100%; max-width: 500px; margin-bottom: 24px;">
        <source src="${podcast.media_url}" type="audio/mp3">
      </audio>

      <div style="background: white; border-radius: 12px; padding: 20px; text-align: left; box-shadow: 0 4px 12px rgba(0,0,0,0.05); max-height: 200px; overflow-y: auto;">
        <h5 style="font-weight: 800; color: #333; margin-bottom: 8px;">📖 Lời đọc trang sách (Transcript):</h5>
        <p style="line-height: 1.6; color: #444;">${transcript}</p>
      </div>
    </div>
  `;
}

// Render Dynamic Flashcards Tab
function renderFlashcardTab(container) {
  const flashcardLessons = (appState.currentLessons || []).filter(l => l.lesson_type === 'flashcard');

  if (flashcardLessons.length === 0) {
    container.innerHTML = '<p>Chưa có bộ Flashcard cho khóa học này.</p>';
    return;
  }

  const cards = flashcardLessons[0].content_json?.cards || [];

  container.innerHTML = `
    <div style="text-align: center;">
      <h4 style="font-weight: 800; margin-bottom: 16px;">🎴 Thẻ Ghi Nhớ Nhanh (Click vào thẻ để lật)</h4>
      <div style="display: flex; gap: 16px; justify-content: center; flex-wrap: wrap;">
        ${cards.map((c, i) => `
          <div class="flashcard-item" onclick="this.classList.toggle('flipped')" style="
            width: 220px; height: 160px; perspective: 1000px; cursor: pointer;
          ">
            <div class="card-inner" style="
              width: 100%; height: 100%; position: relative; transition: transform 0.6s; transform-style: preserve-3d;
            ">
              <div style="
                position: absolute; width: 100%; height: 100%; backface-visibility: hidden; background: linear-gradient(135deg, #0d71f6, #00c6ff); color: white; border-radius: 14px; padding: 20px; display: flex; align-items: center; justify-content: center; font-weight: 800; text-align: center; box-shadow: 0 6px 16px rgba(0,0,0,0.1);
              ">
                ${c.front}
              </div>
              <div style="
                position: absolute; width: 100%; height: 100%; backface-visibility: hidden; background: #ffffff; color: #333; border: 2px solid #0d71f6; border-radius: 14px; padding: 20px; display: flex; align-items: center; justify-content: center; font-weight: 700; text-align: center; transform: rotateY(180deg); box-shadow: 0 6px 16px rgba(0,0,0,0.1);
              ">
                ${c.back}
              </div>
            </div>
          </div>
        `).join('')}
      </div>
    </div>

    <style>
      .flashcard-item.flipped .card-inner {
        transform: rotateY(180deg);
      }
    </style>
  `;
}

// Load Quiz Session (1. Supabase Cloud -> 2. Local API -> 3. Fallback Quizzes)
async function loadQuizSession(container) {
  container.innerHTML = '<div style="text-align: center; padding: 30px;">⏳ Đang khởi tạo bài quiz từ Supabase...</div>';

  let quizzes = null;

  // 1. Supabase Cloud Query
  if (window.supabaseClient) {
    try {
      const { data, error } = await window.supabaseClient
        .from('quizzes')
        .select('*')
        .eq('grade', appState.activeGrade)
        .eq('subject', appState.activeSubject);

      if (!error && data && data.length > 0) {
        quizzes = data.map(q => ({
          id: q.id,
          question: q.question,
          options: typeof q.options_json === 'string' ? JSON.parse(q.options_json) : (q.options_json || []),
          correct_index: q.correct_index,
          explanation: q.explanation,
          difficulty: q.difficulty
        }));
      }
    } catch (sbErr) {
      console.warn("Supabase quizzes error:", sbErr);
    }
  }

  // 2. Local REST API Query
  if (!quizzes) {
    try {
      const res = await fetch(`${API_BASE}/quizzes?grade=${appState.activeGrade}&subject=${encodeURIComponent(appState.activeSubject)}`);
      const contentType = res.headers.get('content-type') || '';
      if (res.ok && contentType.includes('application/json')) {
        const data = await res.json();
        if (data.success && data.quizzes && data.quizzes.length > 0) {
          quizzes = data.quizzes;
        }
      }
    } catch (apiErr) {
      console.warn("Local API quizzes error:", apiErr);
    }
  }

  // 3. Fallback Quiz Data
  if (!quizzes || quizzes.length === 0) {
    quizzes = [
      { id: 1, question: `Tính kết quả: ${appState.activeGrade * 5} + ${appState.activeGrade * 3} = ?`, options: [`${appState.activeGrade * 8}`, `${appState.activeGrade * 7}`, `${appState.activeGrade * 9}`, `${appState.activeGrade * 6}`], correct_index: 0, difficulty: "Dễ" },
      { id: 2, question: `Điền vào chỗ trống: ${appState.activeGrade * 10} - ... = ${appState.activeGrade * 4}`, options: [`${appState.activeGrade * 5}`, `${appState.activeGrade * 6}`, `${appState.activeGrade * 4}`, `${appState.activeGrade * 7}`], correct_index: 1, difficulty: "Khá" },
      { id: 3, question: `Hình nào có 4 cạnh bằng nhau và 4 góc vuông?`, options: ["Hình chữ nhật", "Hình vuông", "Hình tam giác", "Hình tròn"], correct_index: 1, difficulty: "Giỏi" }
    ];
  }

  appState.quizQuestions = quizzes;
  appState.currentQuizIndex = 0;
  appState.userAnswers = [];
  renderQuizRunner(container);
}

// Quiz Game Runner UI
function renderQuizRunner(container) {
  const currentQ = appState.quizQuestions[appState.currentQuizIndex];
  const totalQ = appState.quizQuestions.length;
  const progressPercent = Math.round(((appState.currentQuizIndex + 1) / totalQ) * 100);

  const optionsHTML = currentQ.options.map((opt, idx) => `
    <button class="quiz-option-btn" onclick="selectQuizOption(${idx}, this)">
      <strong>${String.fromCharCode(65 + idx)}.</strong> ${opt}
    </button>
  `).join('');

  container.innerHTML = `
    <div class="quiz-runner-box">
      <div style="display: flex; justify-content: space-between; font-weight: 800; margin-bottom: 8px;">
        <span>Câu hỏi ${appState.currentQuizIndex + 1} / ${totalQ}</span>
        <span style="color: #0d71f6;">⭐ Độ khó: ${currentQ.difficulty}</span>
      </div>

      <div class="quiz-progress-bar">
        <div class="quiz-progress-fill" style="width: ${progressPercent}%;"></div>
      </div>

      <div class="quiz-question-title">${currentQ.question}</div>

      <div class="quiz-options-grid" id="quiz-options-container">
        ${optionsHTML}
      </div>

      <div style="display: flex; justify-content: flex-end; gap: 12px; margin-top: 20px;">
        <button class="btn-card-action" id="next-quiz-btn" style="display: none;" onclick="nextQuestion()">
          ${appState.currentQuizIndex + 1 === totalQ ? 'Nộp Bài & Xem Điểm 🏆' : 'Câu Tiếp Theo ⟫'}
        </button>
      </div>
    </div>
  `;
}

function selectQuizOption(optionIndex, btnElement) {
  const container = document.getElementById('quiz-options-container');
  const buttons = container.querySelectorAll('.quiz-option-btn');
  buttons.forEach(b => b.classList.remove('selected'));
  btnElement.classList.add('selected');

  // Record user answer
  const currentQ = appState.quizQuestions[appState.currentQuizIndex];
  appState.userAnswers[appState.currentQuizIndex] = {
    quiz_id: currentQ.id,
    selected_index: optionIndex
  };

  document.getElementById('next-quiz-btn').style.display = 'inline-block';
}

function nextQuestion() {
  if (appState.currentQuizIndex + 1 < appState.quizQuestions.length) {
    appState.currentQuizIndex++;
    renderQuizRunner(document.getElementById('modal-content-area'));
  } else {
    submitQuizResults();
  }
}

// Submit Quiz Results to Backend API Engine
async function submitQuizResults() {
  const container = document.getElementById('modal-content-area');
  container.innerHTML = '<div style="text-align: center; padding: 40px;">⏳ Đang chấm điểm và lưu kết quả...</div>';

  try {
    const res = await fetch(`${API_BASE}/quiz/submit`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        user_id: appState.currentUser.id,
        student_name: appState.currentUser.name,
        answers: appState.userAnswers
      })
    });
    const result = await res.json();

    if (result.success) {
      container.innerHTML = `
        <div style="text-align: center; padding: 20px;">
          <div style="font-size: 4rem;">🎉</div>
          <h2 style="font-weight: 800; color: #28a745;">${result.badge}</h2>
          <h3 style="font-size: 2rem; font-weight: 900; margin: 12px 0;">Điểm Số: ${result.score} / 100</h3>
          <p style="font-size: 1.1rem; color: #555;">Đúng ${result.correct_count} trên tổng số ${result.total} câu hỏi.</p>

          <button class="btn-combo-action" style="margin-top: 20px;" onclick="loadQuizSession(document.getElementById('modal-content-area'))">
            🔄 Làm Lai Bài Quiz
          </button>
        </div>
      `;
    }
  } catch (err) {
    container.innerHTML = `<p style="color: red;">Lỗi gửi bài quiz: ${err.message}</p>`;
  }
}

// Render Feedback Form (Student -> Teacher)
function renderFeedbackTab(container) {
  container.innerHTML = `
    <div style="max-width: 600px; margin: 0 auto; background: #f8fafc; padding: 20px; border-radius: 16px; border: 1px solid #e2e8f0;">
      <h4 style="font-weight: 800; margin-bottom: 14px; color: #0d71f6;">💬 Gửi Câu Hỏi & Phản Hồi Cho Cô Giáo</h4>
      
      <div style="margin-bottom: 12px;">
        <label style="font-weight: 700; font-size: 0.9rem; display: block; margin-bottom: 4px;">Chủ đề thắc mắc:</label>
        <input type="text" id="feedback-topic" style="width: 100%; padding: 8px 12px; border-radius: 8px; border: 1px solid #ccc;" placeholder="Ví dụ: Bài tập Toán Lớp 1">
      </div>

      <div style="margin-bottom: 16px;">
        <label style="font-weight: 700; font-size: 0.9rem; display: block; margin-bottom: 4px;">Nội dung phản hồi:</label>
        <textarea id="feedback-content" rows="4" style="width: 100%; padding: 8px 12px; border-radius: 8px; border: 1px solid #ccc;" placeholder="Nhập thắc mắc của em..."></textarea>
      </div>

      <button class="btn-card-action" onclick="submitStudentFeedback()">Gửi Phản Hồi ➤</button>
    </div>
  `;
}

async function submitStudentFeedback() {
  const topic = document.getElementById('feedback-topic').value;
  const content = document.getElementById('feedback-content').value;

  if (!topic || !content) {
    alert("Vui lòng nhập đầy đủ chủ đề và nội dung!");
    return;
  }

  try {
    const res = await fetch(`${API_BASE}/feedback/send`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        student_id: appState.currentUser.id,
        student_name: appState.currentUser.name,
        topic: topic,
        content: content
      })
    });
    const data = await res.json();
    if (data.success) {
      alert(data.message);
      closeLearningModal();
    }
  } catch (err) {
    alert("Lỗi gửi phản hồi: " + err.message);
  }
}

// AI Assistant Chat Widget
function toggleAIChat() {
  const box = document.getElementById('ai-chat-box');
  box.classList.toggle('open');
}

async function sendAIMessage() {
  const input = document.getElementById('ai-user-input');
  const msg = input.value.trim();
  if (!msg) return;

  const chatContainer = document.getElementById('ai-chat-messages');

  // User Bubble
  chatContainer.innerHTML += `
    <div class="chat-bubble user">${msg}</div>
  `;
  input.value = '';
  chatContainer.scrollTop = chatContainer.scrollHeight;

  // AI thinking indicator
  const thinkingId = 'thinking-' + Date.now();
  chatContainer.innerHTML += `
    <div class="chat-bubble ai" id="${thinkingId}">🤖 Cô AI đang suy nghĩ...</div>
  `;
  chatContainer.scrollTop = chatContainer.scrollHeight;

  try {
    const res = await fetch(`${API_BASE}/ai/ask`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_id: appState.currentUser.id, message: msg })
    });
    const data = await res.json();

    document.getElementById(thinkingId).remove();

    if (data.success) {
      chatContainer.innerHTML += `
        <div class="chat-bubble ai">${data.reply}</div>
      `;
    }
  } catch (err) {
    document.getElementById(thinkingId).innerText = "🤖 Lỗi kết nối Gia Sư AI.";
  }

  chatContainer.scrollTop = chatContainer.scrollHeight;
}

// Teacher Dashboard Loader
async function loadTeacherDashboard() {
  // Stats
  try {
    const resStats = await fetch(`${API_BASE}/teacher/stats`);
    const dataStats = await resStats.json();
    if (dataStats.success) {
      document.getElementById('stat-students').innerText = dataStats.stats.total_students;
      document.getElementById('stat-quizzes').innerText = dataStats.stats.total_quizzes;
      document.getElementById('stat-results').innerText = dataStats.stats.total_results;
      document.getElementById('stat-feedback').innerText = dataStats.stats.pending_feedback;
    }

    // Feedback List
    const resFb = await fetch(`${API_BASE}/feedback/list?role=teacher`);
    const dataFb = await resFb.json();
    if (dataFb.success) {
      const tbody = document.getElementById('teacher-feedback-tbody');
      tbody.innerHTML = dataFb.feedback.map(f => `
        <tr>
          <td>#${f.id}</td>
          <td><strong>${f.student_name}</strong></td>
          <td>${f.topic}</td>
          <td>${f.content}</td>
          <td><span style="color: ${f.status === 'Pending' ? '#f37021' : '#28a745'}; font-weight: 800;">${f.status}</span></td>
          <td>
            ${f.status === 'Pending' ? `<button class="btn-card-action" onclick="replyFeedbackModal(${f.id})">Phản hồi</button>` : `<span style="font-size:0.8rem; color:#666;">${f.teacher_reply || 'Đã trả lời'}</span>`}
          </td>
        </tr>
      `).join('');
    }

    // 100+ Quiz Bank List
    const resQuiz = await fetch(`${API_BASE}/quiz/bank`);
    const dataQuiz = await resQuiz.json();
    if (dataQuiz.success) {
      const tbody = document.getElementById('teacher-quiz-tbody');
      tbody.innerHTML = dataQuiz.quizzes.slice(0, 15).map(q => `
        <tr>
          <td>#${q.id}</td>
          <td>${q.subject}</td>
          <td>Lớp ${q.grade}</td>
          <td>${q.question}</td>
          <td><span class="bubble-tag">${q.difficulty}</span></td>
        </tr>
      `).join('');
    }

  } catch (err) {
    console.error("Dashboard error:", err);
  }
}

function replyFeedbackModal(feedbackId) {
  const replyText = prompt("Nhập lời phản hồi của Giáo viên gửi tới học sinh:");
  if (!replyText) return;

  fetch(`${API_BASE}/feedback/reply`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ feedback_id: feedbackId, teacher_reply: replyText })
  }).then(r => r.json()).then(d => {
    alert(d.message);
    loadTeacherDashboard();
  });
}

function openAddQuestionModal() {
  const q = prompt("Nhập câu hỏi trắc nghiệm mới:");
  if (!q) return;
  const optA = prompt("Đáp án A:");
  const optB = prompt("Đáp án B:");
  const optC = prompt("Đáp án C:");
  const optD = prompt("Đáp án D:");
  const correctIdx = parseInt(prompt("Vị trí đáp án đúng (0 cho A, 1 cho B, 2 cho C, 3 cho D):", "0"));

  fetch(`${API_BASE}/quiz/add`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      subject: appState.activeSubject,
      grade: appState.activeGrade,
      question: q,
      options: [optA, optB, optC, optD],
      correct_index: correctIdx
    })
  }).then(r => r.json()).then(d => {
    alert(d.message);
    loadTeacherDashboard();
  });
}
