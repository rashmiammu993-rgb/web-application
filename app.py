from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'a_very_secret_key_for_this_app_12345'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

# Enrollments association table
enrollments = db.Table('enrollments',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('course_id', db.Integer, db.ForeignKey('course.id'), primary_key=True)
)

class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(150), nullable=False)
    instructor = db.Column(db.String(100), nullable=False)
    credits = db.Column(db.Integer, nullable=False)
    description = db.Column(db.Text, nullable=True)

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=False)
    dob = db.Column(db.Date, nullable=False)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    courses = db.relationship('Course', secondary=enrollments, backref=db.backref('students', lazy='dynamic'))

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        dob_str = request.form.get('dob')
        gender = request.form.get('gender')
        phone = request.form.get('phone')

        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email address already exists.', 'error')
            return redirect(url_for('signup'))

        # Calculate Age
        dob = datetime.strptime(dob_str, '%Y-%m-%d').date()
        today = datetime.today().date()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')

        new_user = User(
            name=name, 
            email=email, 
            password=hashed_password, 
            dob=dob, 
            age=age, 
            gender=gender, 
            phone=phone
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        flash('Account created successfully! Please log in.', 'success')
        return redirect(url_for('login'))
        
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dashboard'))
        else:
            flash('Login unsuccessful. Please check email and password.', 'error')
            
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

@app.route('/profile')
@login_required
def profile():
    return render_template('profile.html')

@app.route('/settings')
@login_required
def settings():
    return render_template('settings.html')

@app.route('/settings/profile', methods=['POST'])
@login_required
def update_profile():
    name = request.form.get('name')
    phone = request.form.get('phone')
    
    if not name or not phone:
        flash('All fields are required.', 'error')
        return redirect(url_for('settings'))
        
    current_user.name = name
    current_user.phone = phone
    db.session.commit()
    
    flash('Profile updated successfully!', 'success')
    return redirect(url_for('settings'))

@app.route('/settings/password', methods=['POST'])
@login_required
def change_password():
    current_password = request.form.get('current_password')
    new_password = request.form.get('new_password')
    confirm_password = request.form.get('confirm_password')
    
    if not current_password or not new_password or not confirm_password:
        flash('All password fields are required.', 'error')
        return redirect(url_for('settings'))
        
    if not bcrypt.check_password_hash(current_user.password, current_password):
        flash('Current password is incorrect.', 'error')
        return redirect(url_for('settings'))
        
    if new_password != confirm_password:
        flash('New passwords do not match.', 'error')
        return redirect(url_for('settings'))
        
    if len(new_password) < 6:
        flash('New password must be at least 6 characters long.', 'error')
        return redirect(url_for('settings'))
        
    current_user.password = bcrypt.generate_password_hash(new_password).decode('utf-8')
    db.session.commit()
    
    flash('Password changed successfully!', 'success')
    return redirect(url_for('settings'))

@app.route('/courses')
@login_required
def courses():
    all_courses = Course.query.all()
    return render_template('courses.html', courses=all_courses)

@app.route('/courses/enroll/<int:course_id>', methods=['POST'])
@login_required
def enroll_course(course_id):
    course = Course.query.get_or_404(course_id)
    if course in current_user.courses:
        flash(f'You are already enrolled in {course.name}.', 'info')
    else:
        current_user.courses.append(course)
        db.session.commit()
        flash(f'Successfully enrolled in {course.name}!', 'success')
    return redirect(url_for('courses'))

@app.route('/courses/drop/<int:course_id>', methods=['POST'])
@login_required
def drop_course(course_id):
    course = Course.query.get_or_404(course_id)
    if course in current_user.courses:
        current_user.courses.remove(course)
        db.session.commit()
        flash(f'Successfully dropped {course.name}.', 'success')
    else:
        flash(f'You are not enrolled in {course.name}.', 'error')
    return redirect(url_for('courses'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Seed courses if they don't exist
        if Course.query.count() == 0:
            sample_courses = [
                Course(code="AI-101", name="Introduction to Artificial Intelligence", instructor="Dr. Alice Smith", credits=3, 
                       description="Learn the fundamental concepts of AI, search algorithms, state space representation, and basic heuristics."),
                Course(code="DS-202", name="Machine Learning Essentials", instructor="Prof. John Doe", credits=4,
                       description="A comprehensive guide to supervised and unsupervised learning, regression, decision trees, and model evaluation."),
                Course(code="NLP-303", name="Natural Language Processing", instructor="Prof. Alan Turing", credits=4,
                       description="Dive into tokenization, parsing, sentiment analysis, word embeddings, and transformers for sequence models."),
                Course(code="DL-404", name="Deep Learning & Neural Networks", instructor="Dr. Grace Hopper", credits=4,
                       description="Explore artificial neural networks, backpropagation, CNNs for computer vision, and RNNs/LSTMs for sequence modeling."),
                Course(code="SQL-505", name="SQL & Data Warehousing", instructor="Dr. Edgar Codd", credits=3,
                       description="Master advanced SQL queries, database indexing, normalization, and building data pipelines for data analysis.")
            ]
            db.session.bulk_save_objects(sample_courses)
            db.session.commit()
    app.run(debug=True)
