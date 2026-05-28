from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import hashlib
import os
from config import SECRET_KEY, DATABASE, DEBUG

app = Flask(__name__)
app.secret_key = SECRET_KEY

FACULTY = [
    {
        "name": "Dr. Ananya Sharma",
        "title": "Professor of Computer Science",
        "specialization": "Python & Data Science",
        "courses": 3,
        "students": 4200,
        "avatar": "AS",
        "color": "#e94560",
        "bio": "PhD from IIT Delhi. 12 years of industry and academic experience in Python, ML and Data Engineering."
    },
    {
        "name": "Prof. Rahul Mehta",
        "title": "Senior Web Developer & Educator",
        "specialization": "Full Stack Development",
        "courses": 4,
        "students": 5800,
        "avatar": "RM",
        "color": "#0f3460",
        "bio": "Ex-Google engineer. 10 years building web products. Passionate about teaching modern web technologies."
    },
    {
        "name": "Dr. Priya Nair",
        "title": "AI/ML Research Scientist",
        "specialization": "Machine Learning & AI",
        "courses": 3,
        "students": 3100,
        "avatar": "PN",
        "color": "#533483",
        "bio": "PhD in AI from IISc Bangalore. Published researcher with expertise in deep learning and NLP."
    },
    {
        "name": "Mr. Karan Verma",
        "title": "DevOps & Cloud Architect",
        "specialization": "Cloud & Cybersecurity",
        "courses": 2,
        "students": 2600,
        "avatar": "KV",
        "color": "#1a7431",
        "bio": "AWS Certified Solutions Architect. 8 years in DevOps, cloud infrastructure, and cybersecurity."
    },
]

QUIZ_DATA = {
    1: [
        {"question": "What is Python?", "options": ["A snake", "A programming language", "A web browser", "An OS"], "answer": 1},
        {"question": "Which keyword defines a function in Python?", "options": ["func", "function", "def", "define"], "answer": 2},
        {"question": "What does 'len()' return?", "options": ["Last element", "Length of object", "Boolean", "Index"], "answer": 1},
        {"question": "Which data type stores key-value pairs?", "options": ["list", "tuple", "dictionary", "set"], "answer": 2},
        {"question": "What symbol is used for comments in Python?", "options": ["//", "/*", "#", "--"], "answer": 2},
    ],
    2: [
        {"question": "What does HTML stand for?", "options": ["Hyper Text Markup Language", "High Tech ML", "Hyperlink Text ML", "None"], "answer": 0},
        {"question": "Which tag is used for the largest heading?", "options": ["<h6>", "<h1>", "<head>", "<title>"], "answer": 1},
        {"question": "What does CSS stand for?", "options": ["Computer Style Sheets", "Cascading Style Sheets", "Creative Style Syntax", "Color Style Sheets"], "answer": 1},
        {"question": "Which property sets text color?", "options": ["font-color", "color", "text-color", "style"], "answer": 1},
        {"question": "What is the correct HTML for a link?", "options": ["<a url=''>", "<link>", "<a href=''>", "<url>"], "answer": 2},
    ],
    3: [
        {"question": "Which method adds element to end of array?", "options": ["push()", "pop()", "shift()", "concat()"], "answer": 0},
        {"question": "How do you declare a variable in JavaScript?", "options": ["var/let/const", "dim", "int", "declare"], "answer": 0},
        {"question": "Which operator checks strict equality?", "options": ["==", "!=", "===", "=>"], "answer": 2},
        {"question": "What does DOM stand for?", "options": ["Document Object Model", "Data Object Management", "Direct Object Mode", "None"], "answer": 0},
        {"question": "Which method selects element by ID?", "options": ["getElement()", "querySelector()", "getElementById()", "findById()"], "answer": 2},
    ],
    4: [
        {"question": "What library is used for data manipulation?", "options": ["NumPy", "Pandas", "Matplotlib", "Scikit"], "answer": 1},
        {"question": "What does CSV stand for?", "options": ["Comma Separated Values", "Computer Saved Values", "Central Server Values", "None"], "answer": 0},
        {"question": "Which function reads a CSV in pandas?", "options": ["read_file()", "read_csv()", "open_csv()", "import_csv()"], "answer": 1},
        {"question": "What library is used for plotting graphs?", "options": ["Seaborn", "Matplotlib", "Both", "None"], "answer": 2},
        {"question": "What is a DataFrame?", "options": ["A function", "A 2D data structure", "A loop", "A module"], "answer": 1},
    ],
    5: [
        {"question": "What is supervised learning?", "options": ["Learning with labels", "Learning without labels", "Manual coding", "None"], "answer": 0},
        {"question": "Which algorithm is used for classification?", "options": ["Linear Regression", "K-Means", "Decision Tree", "PCA"], "answer": 2},
        {"question": "What does 'overfitting' mean?", "options": ["Model too simple", "Model memorized training data", "Bad data", "None"], "answer": 1},
        {"question": "Which library provides ML algorithms in Python?", "options": ["TensorFlow", "scikit-learn", "Keras", "All"], "answer": 3},
        {"question": "What is a feature in ML?", "options": ["A label", "An input variable", "A prediction", "A model"], "answer": 1},
    ],
    6: [
        {"question": "What does SQL stand for?", "options": ["Structured Query Language", "Simple Query Logic", "System Query Layer", "None"], "answer": 0},
        {"question": "Which command retrieves data?", "options": ["INSERT", "SELECT", "UPDATE", "DELETE"], "answer": 1},
        {"question": "Which clause filters rows?", "options": ["ORDER BY", "GROUP BY", "WHERE", "HAVING"], "answer": 2},
        {"question": "What does PRIMARY KEY do?", "options": ["Duplicates rows", "Uniquely identifies rows", "Deletes rows", "None"], "answer": 1},
        {"question": "Which JOIN returns all rows from both tables?", "options": ["INNER JOIN", "LEFT JOIN", "FULL OUTER JOIN", "RIGHT JOIN"], "answer": 2},
    ],
    7: [
        {"question": "What does OOP stand for?", "options": ["Object Oriented Programming", "Open Output Process", "Only One Path", "None"], "answer": 0},
        {"question": "Which concept hides internal data?", "options": ["Inheritance", "Polymorphism", "Encapsulation", "Abstraction"], "answer": 2},
        {"question": "What is a constructor?", "options": ["A destructor", "A method that initializes an object", "A loop", "A variable"], "answer": 1},
        {"question": "What is inheritance?", "options": ["Hiding data", "Acquiring properties from parent class", "Creating objects", "None"], "answer": 1},
        {"question": "What is polymorphism?", "options": ["Many forms of one function", "One form of many functions", "Data hiding", "None"], "answer": 0},
    ],
    8: [
        {"question": "What is a Git repository?", "options": ["A folder", "A version-controlled project storage", "A server", "A database"], "answer": 1},
        {"question": "Which command stages changes?", "options": ["git commit", "git push", "git add", "git pull"], "answer": 2},
        {"question": "What does 'git pull' do?", "options": ["Uploads local changes", "Downloads remote changes", "Creates a branch", "Deletes files"], "answer": 1},
        {"question": "What is a branch in Git?", "options": ["A separate line of development", "A file", "A commit message", "None"], "answer": 0},
        {"question": "What does 'git merge' do?", "options": ["Deletes a branch", "Combines branches", "Resets changes", "None"], "answer": 1},
    ],
    9: [
        {"question": "What is a REST API?", "options": ["A database", "An architectural style for web services", "A programming language", "None"], "answer": 1},
        {"question": "Which HTTP method retrieves data?", "options": ["POST", "PUT", "GET", "DELETE"], "answer": 2},
        {"question": "What does JSON stand for?", "options": ["Java Syntax Object Notation", "JavaScript Object Notation", "Just Some Old Nonsense", "None"], "answer": 1},
        {"question": "Which status code means success?", "options": ["404", "500", "200", "301"], "answer": 2},
        {"question": "What is an API endpoint?", "options": ["A URL that accepts requests", "A database table", "A server", "None"], "answer": 0},
    ],
    10: [
        {"question": "What is cybersecurity?", "options": ["Designing websites", "Protecting systems from digital attacks", "Writing code", "None"], "answer": 1},
        {"question": "What is a firewall?", "options": ["A cooling system", "A network security barrier", "A programming tool", "None"], "answer": 1},
        {"question": "What does HTTPS stand for?", "options": ["Hyper Text Transfer Protocol Secure", "High Tech Transfer Protocol", "Hyper Tool Transfer Protocol", "None"], "answer": 0},
        {"question": "What is phishing?", "options": ["A fishing sport", "A cyber attack to steal information", "A coding technique", "None"], "answer": 1},
        {"question": "What is two-factor authentication?", "options": ["Using two passwords", "Verification using two different methods", "Logging in twice", "None"], "answer": 1},
    ],
}


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            price REAL NOT NULL,
            video_url TEXT NOT NULL,
            instructor TEXT NOT NULL DEFAULT 'Faculty',
            category TEXT NOT NULL DEFAULT 'General',
            duration TEXT NOT NULL DEFAULT '4 hours',
            level TEXT NOT NULL DEFAULT 'Beginner'
        );

        CREATE TABLE IF NOT EXISTS cart (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            score INTEGER NOT NULL
        );
    ''')

    cursor.execute("SELECT COUNT(*) FROM courses")
    count = cursor.fetchone()[0]
    if count == 0:
        sample_courses = [
            ('Python Programming', 'Master Python from scratch — variables, loops, functions, OOP, file handling and more. Build real projects step by step.', 1499, 'https://www.youtube.com/embed/rfscVS0vtbw', 'Dr. Ananya Sharma', 'Programming', '8 hours', 'Beginner'),
            ('Web Development with HTML & CSS', 'Build beautiful, responsive websites using HTML5 and CSS3. Covers Flexbox, Grid, animations and real-world layouts.', 1999, 'https://www.youtube.com/embed/pQN-pnXPaVg', 'Prof. Rahul Mehta', 'Web Dev', '10 hours', 'Beginner'),
            ('JavaScript Essentials', 'Master JavaScript from scratch. DOM manipulation, events, ES6+, async/await, Fetch API and more practical projects.', 2499, 'https://www.youtube.com/embed/PkZNo7MFNFg', 'Prof. Rahul Mehta', 'Web Dev', '12 hours', 'Intermediate'),
            ('Data Science with Python', 'Explore data science using Python, Pandas, NumPy and Matplotlib. Analyse real datasets and create visualisations.', 3499, 'https://www.youtube.com/embed/ua-CiDNNj30', 'Dr. Ananya Sharma', 'Data Science', '14 hours', 'Intermediate'),
            ('Machine Learning Basics', 'Introduction to ML concepts, algorithms and Python sklearn. Build classification, regression and clustering models.', 4499, 'https://www.youtube.com/embed/aircAruvnKk', 'Dr. Priya Nair', 'AI & ML', '16 hours', 'Intermediate'),
            ('SQL & Database Design', 'Learn SQL from basics to advanced queries. Database design, normalisation, joins and working with real databases.', 1799, 'https://www.youtube.com/embed/HXV3zeQKqGY', 'Dr. Ananya Sharma', 'Database', '8 hours', 'Beginner'),
            ('Object-Oriented Programming', 'Deep dive into OOP concepts — classes, objects, inheritance, polymorphism, encapsulation and abstraction with Python.', 2199, 'https://www.youtube.com/embed/JeznW_7DlB0', 'Dr. Priya Nair', 'Programming', '10 hours', 'Intermediate'),
            ('Git & Version Control', 'Master Git and GitHub for professional version control. Branching, merging, pull requests and collaborative workflows.', 999, 'https://www.youtube.com/embed/RGOj5yH7evk', 'Mr. Karan Verma', 'DevOps', '5 hours', 'Beginner'),
            ('REST API Development', 'Build and consume REST APIs. Covers HTTP methods, JSON, authentication, Flask API development and Postman testing.', 2999, 'https://www.youtube.com/embed/GZvSYJDk-us', 'Prof. Rahul Mehta', 'Web Dev', '12 hours', 'Intermediate'),
            ('Cybersecurity Fundamentals', 'Learn the core concepts of cybersecurity — threats, firewalls, encryption, ethical hacking basics and best practices.', 3999, 'https://www.youtube.com/embed/hXSFdwIOfnE', 'Mr. Karan Verma', 'Security', '14 hours', 'Beginner'),
        ]
        cursor.executemany(
            'INSERT INTO courses (title, description, price, video_url, instructor, category, duration, level) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
            sample_courses
        )

    conn.commit()
    conn.close()


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def get_cart_count():
    if 'user_id' not in session:
        return 0
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) as cnt FROM cart WHERE user_id = ?', (session['user_id'],))
        count = cursor.fetchone()['cnt']
        conn.close()
        return count
    except Exception:
        return 0


@app.route('/')
def index():
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM courses ORDER BY id')
        all_courses = cursor.fetchall()

        enrolled_ids = set()
        cart_ids = set()

        if 'user_id' in session:
            cursor.execute('SELECT course_id FROM enrollments WHERE user_id = ?', (session['user_id'],))
            enrolled_ids = {row['course_id'] for row in cursor.fetchall()}
            cursor.execute('SELECT course_id FROM cart WHERE user_id = ?', (session['user_id'],))
            cart_ids = {row['course_id'] for row in cursor.fetchall()}

        conn.close()
    except Exception:
        all_courses = []
        enrolled_ids = set()
        cart_ids = set()

    total_students = 15700
    total_courses = len(all_courses)
    total_faculty = len(FACULTY)

    return render_template(
        'index.html',
        courses=all_courses,
        enrolled_ids=enrolled_ids,
        cart_ids=cart_ids,
        cart_count=get_cart_count(),
        faculty=FACULTY,
        stats={'students': total_students, 'courses': total_courses, 'faculty': total_faculty}
    )


@app.route('/dashboard')
def dashboard():
    return redirect(url_for('index'))


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        if not name or not email or not password:
            flash('All fields are required.', 'error')
            return render_template('signup.html')

        try:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO users (name, email, password) VALUES (?, ?, ?)',
                (name, email, hash_password(password))
            )
            conn.commit()
            conn.close()
            flash('Account created! Please log in.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Email already registered.', 'error')
            return render_template('signup.html')
        except Exception:
            flash('Something went wrong. Please try again.', 'error')
            return render_template('signup.html')

    return render_template('signup.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        if not email or not password:
            flash('Email and password are required.', 'error')
            return render_template('login.html')

        try:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute(
                'SELECT * FROM users WHERE email = ? AND password = ?',
                (email, hash_password(password))
            )
            user = cursor.fetchone()
            conn.close()

            if user:
                session['user_id'] = user['id']
                session['user_name'] = user['name']
                return redirect(url_for('index'))
            else:
                flash('Invalid email or password.', 'error')
        except Exception:
            flash('Something went wrong. Please try again.', 'error')

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


@app.route('/add_to_cart/<int:course_id>')
def add_to_cart(course_id):
    if 'user_id' not in session:
        flash('Please log in to add courses to your cart.', 'info')
        return redirect(url_for('login'))

    try:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute('SELECT id FROM enrollments WHERE user_id = ? AND course_id = ?', (session['user_id'], course_id))
        if cursor.fetchone():
            flash('You are already enrolled in this course.', 'info')
            conn.close()
            return redirect(url_for('index'))

        cursor.execute('SELECT id FROM cart WHERE user_id = ? AND course_id = ?', (session['user_id'], course_id))
        if cursor.fetchone():
            flash('Course is already in your cart.', 'info')
            conn.close()
            return redirect(url_for('index'))

        cursor.execute('INSERT INTO cart (user_id, course_id) VALUES (?, ?)', (session['user_id'], course_id))
        conn.commit()
        conn.close()
        flash('Course added to cart!', 'success')
    except Exception:
        flash('Error adding to cart.', 'error')

    return redirect(url_for('index'))


@app.route('/cart')
def cart():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT c.id as cart_id, courses.id, courses.title, courses.description,
                   courses.price, courses.instructor, courses.category, courses.level
            FROM cart c
            JOIN courses ON c.course_id = courses.id
            WHERE c.user_id = ?
        ''', (session['user_id'],))
        cart_courses = cursor.fetchall()
        total = sum(course['price'] for course in cart_courses)
        conn.close()
    except Exception:
        flash('Error loading cart.', 'error')
        cart_courses = []
        total = 0

    return render_template('cart.html', cart_courses=cart_courses, total=total, cart_count=get_cart_count())


@app.route('/remove/<int:cart_id>')
def remove_from_cart(cart_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM cart WHERE id = ? AND user_id = ?', (cart_id, session['user_id']))
        conn.commit()
        conn.close()
        flash('Course removed from cart.', 'success')
    except Exception:
        flash('Error removing course.', 'error')

    return redirect(url_for('cart'))


@app.route('/checkout')
def checkout():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT course_id FROM cart WHERE user_id = ?', (session['user_id'],))
        cart_items = cursor.fetchall()

        if not cart_items:
            flash('Your cart is empty.', 'info')
            conn.close()
            return redirect(url_for('cart'))

        for item in cart_items:
            cursor.execute('SELECT id FROM enrollments WHERE user_id = ? AND course_id = ?', (session['user_id'], item['course_id']))
            if not cursor.fetchone():
                cursor.execute('INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', (session['user_id'], item['course_id']))

        cursor.execute('DELETE FROM cart WHERE user_id = ?', (session['user_id'],))
        conn.commit()
        conn.close()
        flash('Checkout successful! You are now enrolled in all courses.', 'success')
    except Exception:
        flash('Error during checkout.', 'error')

    return redirect(url_for('index'))


@app.route('/course/<int:course_id>')
def course(course_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM enrollments WHERE user_id = ? AND course_id = ?', (session['user_id'], course_id))
        if not cursor.fetchone():
            flash('Please enroll in this course to access it.', 'error')
            conn.close()
            return redirect(url_for('index'))

        cursor.execute('SELECT * FROM courses WHERE id = ?', (course_id,))
        course_data = cursor.fetchone()
        conn.close()

        if not course_data:
            flash('Course not found.', 'error')
            return redirect(url_for('index'))

    except Exception:
        flash('Error loading course.', 'error')
        return redirect(url_for('index'))

    return render_template('course.html', course=course_data, cart_count=get_cart_count())


@app.route('/quiz/<int:course_id>')
def quiz(course_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM enrollments WHERE user_id = ? AND course_id = ?', (session['user_id'], course_id))
        if not cursor.fetchone():
            flash('Please enroll in this course first.', 'error')
            conn.close()
            return redirect(url_for('index'))

        cursor.execute('SELECT * FROM courses WHERE id = ?', (course_id,))
        course_data = cursor.fetchone()
        conn.close()
    except Exception:
        flash('Error loading quiz.', 'error')
        return redirect(url_for('index'))

    questions = QUIZ_DATA.get(course_id, QUIZ_DATA[1])
    return render_template('quiz.html', course=course_data, questions=questions, course_id=course_id, cart_count=get_cart_count())


@app.route('/result', methods=['POST'])
def result():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    try:
        course_id = int(request.form.get('course_id', 1))
        questions = QUIZ_DATA.get(course_id, QUIZ_DATA[1])
        score = 0

        for i, q in enumerate(questions):
            user_answer = request.form.get(f'q{i}')
            if user_answer is not None and int(user_answer) == q['answer']:
                score += 1

        total = len(questions)
        percentage = int((score / total) * 100)

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO results (user_id, course_id, score) VALUES (?, ?, ?)', (session['user_id'], course_id, percentage))
        cursor.execute('SELECT * FROM courses WHERE id = ?', (course_id,))
        course_data = cursor.fetchone()
        conn.commit()
        conn.close()

    except Exception:
        flash('Error calculating result.', 'error')
        return redirect(url_for('index'))

    return render_template('result.html', score=score, total=total, percentage=percentage, course=course_data, cart_count=get_cart_count())


@app.route('/search')
def search():
    query = request.args.get('query', '').strip()

    try:
        conn = get_db()
        cursor = conn.cursor()

        if query:
            like_query = f'%{query}%'
            cursor.execute(
                'SELECT * FROM courses WHERE title LIKE ? OR description LIKE ? ORDER BY id',
                (like_query, like_query)
            )
            courses = cursor.fetchall()
        else:
            cursor.execute('SELECT * FROM courses ORDER BY id')
            courses = cursor.fetchall()

        enrolled_ids = set()
        cart_ids = set()

        if 'user_id' in session:
            cursor.execute('SELECT course_id FROM enrollments WHERE user_id = ?', (session['user_id'],))
            enrolled_ids = {row['course_id'] for row in cursor.fetchall()}
            cursor.execute('SELECT course_id FROM cart WHERE user_id = ?', (session['user_id'],))
            cart_ids = {row['course_id'] for row in cursor.fetchall()}

        conn.close()
    except Exception as e:
        print(f"Search error: {e}")
        courses = []
        enrolled_ids = set()
        cart_ids = set()

    total_courses = 10
    total_faculty = len(FACULTY)

    return render_template(
        'index.html',
        courses=courses,
        enrolled_ids=enrolled_ids,
        cart_ids=cart_ids,
        cart_count=get_cart_count(),
        faculty=FACULTY,
        stats={'students': 15700, 'courses': total_courses, 'faculty': total_faculty},
        search_query=query
    )


@app.route('/recommendations')
def recommendations():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    try:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT courses.category FROM enrollments
            JOIN courses ON enrollments.course_id = courses.id
            WHERE enrollments.user_id = ?
        ''', (session['user_id'],))
        enrolled_categories = {row['category'] for row in cursor.fetchall()}

        cursor.execute('SELECT course_id FROM enrollments WHERE user_id = ?', (session['user_id'],))
        enrolled_ids = {row['course_id'] for row in cursor.fetchall()}

        cursor.execute('SELECT course_id FROM cart WHERE user_id = ?', (session['user_id'],))
        cart_ids = {row['course_id'] for row in cursor.fetchall()}

        if enrolled_categories:
            placeholders = ','.join('?' * len(enrolled_categories))
            cursor.execute(
                f'SELECT * FROM courses WHERE category IN ({placeholders}) AND id NOT IN ({",".join("?" * len(enrolled_ids)) if enrolled_ids else "0"})',
                list(enrolled_categories) + list(enrolled_ids)
            )
            recommended = cursor.fetchall()
        else:
            cursor.execute('SELECT * FROM courses WHERE id NOT IN (%s)' % ','.join('?' * len(enrolled_ids)) if enrolled_ids else 'SELECT * FROM courses', list(enrolled_ids) if enrolled_ids else [])
            recommended = cursor.fetchall()[:4]

        conn.close()
    except Exception:
        recommended = []
        enrolled_ids = set()
        cart_ids = set()

    return render_template('recommendations.html',
                           recommended=recommended,
                           enrolled_ids=enrolled_ids,
                           cart_ids=cart_ids,
                           cart_count=get_cart_count())


@app.route('/chatbot', methods=['POST'])
def chatbot():
    from flask import jsonify
    message = request.json.get('message', '').lower().strip()

    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT title, category, price FROM courses ORDER BY id')
        all_courses = cursor.fetchall()

        enrolled_count = 0
        if 'user_id' in session:
            cursor.execute('SELECT COUNT(*) as cnt FROM enrollments WHERE user_id = ?', (session['user_id'],))
            enrolled_count = cursor.fetchone()['cnt']
        conn.close()
    except Exception:
        all_courses = []
        enrolled_count = 0

    course_list = ', '.join([c['title'] for c in all_courses[:5]])

    if any(word in message for word in ['hello', 'hi', 'hey', 'hii']):
        reply = "Hello! Welcome to EduLearn. I can help you with courses, enrollment, cart, quizzes and more. What would you like to know?"

    elif any(word in message for word in ['course', 'courses', 'available', 'list', 'show']):
        reply = f"We have {len(all_courses)} courses available! Some popular ones: {course_list} and more. Browse all courses on the dashboard above."

    elif any(word in message for word in ['enroll', 'enrollment', 'join', 'buy', 'purchase']):
        reply = "To enroll: 1) Create a free account or login. 2) Browse courses and click 'Add to Cart'. 3) Go to Cart and click 'Checkout'. You will get instant access!"

    elif any(word in message for word in ['cart', 'basket']):
        reply = "Your cart stores courses before checkout. Click the Cart button in the top menu to view items, remove courses or proceed to checkout."

    elif any(word in message for word in ['quiz', 'test', 'exam', 'mcq']):
        reply = "After enrolling in a course, open it and click 'Take Quiz'. Answer all MCQ questions and submit to get your instant score and result!"

    elif any(word in message for word in ['price', 'cost', 'fee', 'free', 'paid', 'rupee']):
        reply = "Course prices range from ₹999 to ₹4499. Each course gives you lifetime access, quiz, and certificate. Sign up is completely free!"

    elif any(word in message for word in ['certificate', 'completion']):
        reply = "Yes! After completing a course and taking the quiz, you earn a Certificate of Completion. It shows your score and course details."

    elif any(word in message for word in ['faculty', 'teacher', 'instructor', 'professor']):
        reply = "Our faculty includes Dr. Ananya Sharma (Python/Data Science), Prof. Rahul Mehta (Web Dev), Dr. Priya Nair (AI/ML) and Mr. Karan Verma (DevOps/Security). Scroll to the Faculty section to learn more!"

    elif any(word in message for word in ['login', 'sign in', 'signin', 'account', 'register', 'signup', 'sign up']):
        reply = "You can Sign Up for free at the top right corner. Already have an account? Click Login. It only takes a few seconds!"

    elif any(word in message for word in ['recommend', 'suggestion', 'suggest', 'what should']):
        reply = "We recommend courses based on what you have already enrolled in! Enroll in your first course and our AI will suggest similar ones for you on the dashboard."

    elif any(word in message for word in ['my course', 'enrolled', 'my enrollment']):
        if 'user_id' in session:
            reply = f"You are currently enrolled in {enrolled_count} course(s). Open any enrolled course from the dashboard to access videos and quizzes."
        else:
            reply = "Please login to see your enrolled courses. Click the Login button at the top right."

    elif any(word in message for word in ['python', 'javascript', 'sql', 'web', 'data science', 'machine learning', 'ml', 'ai', 'git', 'api', 'security', 'oop']):
        reply = f"Great interest! We have courses on that topic. Check our course grid on the dashboard and use the category filter buttons to find exactly what you need."

    elif any(word in message for word in ['help', 'support', 'contact']):
        reply = "I am here to help! You can ask me about: courses, enrollment, cart, quiz, faculty, pricing, certificates, or recommendations. What do you need?"

    elif any(word in message for word in ['thank', 'thanks', 'ok', 'okay', 'great', 'good']):
        reply = "You are welcome! Happy learning at EduLearn. Feel free to ask if you need anything else!"

    else:
        reply = "I am not sure about that. You can ask me about: courses, enrollment, cart, quiz, pricing, faculty, or certificates. How can I help you?"

    return jsonify({'reply': reply})


if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=DEBUG, host='0.0.0.0', port=port)
