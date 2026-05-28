-- Faculty Course Management System
-- MySQL equivalent schema (app uses SQLite with same structure)

CREATE DATABASE IF NOT EXISTS faculty_cms;
USE faculty_cms;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL
);

CREATE TABLE IF NOT EXISTS courses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    video_url VARCHAR(500) NOT NULL
);

CREATE TABLE IF NOT EXISTS cart (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    course_id INT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (course_id) REFERENCES courses(id)
);

CREATE TABLE IF NOT EXISTS enrollments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    course_id INT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (course_id) REFERENCES courses(id)
);

CREATE TABLE IF NOT EXISTS results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    course_id INT NOT NULL,
    score INT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (course_id) REFERENCES courses(id)
);

-- Sample courses
INSERT INTO courses (title, description, price, video_url) VALUES
('Python Programming', 'Learn Python from basics to advanced.', 1499, 'https://www.youtube.com/embed/rfscVS0vtbw'),
('Web Development', 'Build websites with HTML5 and CSS3.', 1999, 'https://www.youtube.com/embed/pQN-pnXPaVg'),
('JavaScript Essentials', 'Master JavaScript from scratch.', 2499, 'https://www.youtube.com/embed/PkZNo7MFNFg'),
('Data Science', 'Explore data science with Python.', 3499, 'https://www.youtube.com/embed/ua-CiDNNj30'),
('Machine Learning', 'Introduction to ML with Python.', 4499, 'https://www.youtube.com/embed/aircAruvnKk');
