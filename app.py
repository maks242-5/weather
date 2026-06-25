import sqlite3
from flask import Flask, redirect, url_for, request, flash, render_template
from flask_login import UserMixin, LoginManager, login_user, current_user, login_required, logout_user
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'weather-app-super-secret-key-999'
csrf = CSRFProtect(app)

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT,
            password TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

class User(UserMixin):
    def __init__(self, id, username, password):
        self.id = str(id)
        self.username = username
        self.password = password

    @staticmethod
    def get(user_id):
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
        conn.close()
        if user is None:
            return None
        return User(user['id'], user['username'], user['password'])

    @staticmethod
    def find_by_username(username):
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        if user is None:
            return None
        return User(user['id'], user['username'], user['password'])

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.get(user_id)

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('nickname')
        password = request.form.get('password')
        
        user = User.find_by_username(username)
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash("Вхід успішний!")
            return redirect(url_for('dashboard'))
        else:
            flash("Невірний нікнейм або пароль.")
            return redirect(url_for('login'))
            
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('nickname')
        email = request.form.get('email')
        password = request.form.get('password')
        
        hashed = generate_password_hash(password)
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO users (username, email, password) VALUES (?, ?, ?)', (username, email, hashed))
            conn.commit()
            conn.close()
            flash("Реєстрація успішна, увійдіть у свій акаунт.")
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            conn.close()
            flash("Користувач з таким нікнеймом вже існує. Спробуйте інший.")
            return redirect(url_for('register'))
            
    return render_template('register.html')

@app.route('/weather', methods=['GET', 'POST'])
@app.route('/dashboard', methods=['GET', 'POST'])
@login_required
def dashboard():
    if request.method == 'POST':
        city = request.form.get('city')
        flash(f"Пошук погоди для міста: {city} (тут можна підключити API)")
        
    return render_template('weather.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Ви вийшли з акаунту.")
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True, port=8000)