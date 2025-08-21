from flask import Flask, render_template, redirect, url_for, request, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Bug

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bugs.db'

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ---------- Routes ----------
@app.route('/')
def home():
    return redirect(url_for('dashboard'))

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if len(password) < 8:
            flash("Password must be at least 8 characters!", "danger")
            return redirect(url_for('register'))

        user = User(username=username, password=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        flash("Registered successfully! Please login.", "success")
        return redirect(url_for('login'))
    return render_template('login.html', register=True)

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            flash("Login successful!", "success")
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid credentials!", "danger")
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Logged out successfully!", "info")
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    bugs = Bug.query.filter_by(user_id=current_user.id).all()
    last_bug = session.get("last_bug")
    return render_template('dashboard.html', bugs=bugs, last_bug=last_bug)

@app.route('/report', methods=['GET','POST'])
@login_required
def report():
    if request.method == 'POST':
        title = request.form['title']
        desc = request.form['description']
        bug = Bug(title=title, description=desc, user_id=current_user.id)
        db.session.add(bug)
        db.session.commit()
        session['last_bug'] = title  # store last submitted title in session
        flash("Bug reported successfully!", "success")
        return redirect(url_for('dashboard'))
    return render_template('report.html')

# ---------- Create DB ----------
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
