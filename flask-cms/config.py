import os

SECRET_KEY = os.environ.get('SESSION_SECRET', 'faculty_cms_secret_key_2024')
DATABASE = os.path.join(os.path.dirname(__file__), 'database.db')

DEBUG = True
