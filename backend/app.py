import os
import jwt
import datetime
from functools import wraps
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_cors import CORS

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'super-secret-key-123'

# Absolute path for database to ensure it's generated inside backend/
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'database.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
CORS(app)  # Enable Cross-Origin Resource Sharing on all routes

# Many-to-many relationship helper table
enrollments = db.Table('enrollments',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('course_id', db.Integer, db.ForeignKey('course.id'), primary_key=True)
)

# Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    dob = db.Column(db.String(20), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(20), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    
    # Relationship to Course model
    courses = db.relationship('Course', secondary=enrollments, backref=db.backref('students', lazy='dynamic'))

    def calculate_age(dob_str):
        try:
            birth_date = datetime.datetime.strptime(dob_str, "%Y-%m-%d")
            today = datetime.date.today()
            return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        except Exception:
            return 21  # Default fallback if parsing issues occur

class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    instructor = db.Column(db.String(100), nullable=False)
    credits = db.Column(db.Integer, nullable=False)
    description = db.Column(db.Text, nullable=False)


# JWT Token Required Decorator
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        # Check Authorization Header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            if auth_header.startswith('Bearer '):
                token = auth_header.split(' ')[1]
        
        if not token:
            return jsonify({'message': 'Authorization token is missing!'}), 401
            
        try:
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
            current_user = db.session.get(User, data['user_id'])
            if not current_user:
                return jsonify({'message': 'User not found!'}), 401
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token has expired!'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'Invalid token!'}), 401
            
        return f(current_user, *args, **kwargs)
    return decorated


# --- AUTH ENDPOINTS ---

@app.route('/api/auth/signup', methods=['POST'])
def signup():
    data = request.get_json()
    if not data:
        return jsonify({'message': 'Missing request payload'}), 400
        
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    dob = data.get('dob')
    gender = data.get('gender')
    phone = data.get('phone')
    
    if not all([name, email, password, dob, gender, phone]):
        return jsonify({'message': 'All registration fields are required.'}), 400
        
    if User.query.filter_by(email=email).first():
        return jsonify({'message': 'Email already registered.'}), 400
        
    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    computed_age = User.calculate_age(dob)
    
    new_user = User(
        name=name,
        email=email,
        password=hashed_password,
        dob=dob,
        age=computed_age,
        gender=gender,
        phone=phone
    )
    
    db.session.add(new_user)
    db.session.commit()
    return jsonify({'message': 'Student registered successfully!'}), 201


@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data:
        return jsonify({'message': 'Missing credentials'}), 400
        
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({'message': 'Email and password are required.'}), 400
        
    user = User.query.filter_by(email=email).first()
    if not user or not bcrypt.check_password_hash(user.password, password):
        return jsonify({'message': 'Invalid email or password.'}), 401
        
    # Generate JWT Token valid for 24 hours
    token = jwt.encode({
        'user_id': user.id,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }, app.config['SECRET_KEY'], algorithm="HS256")
    
    return jsonify({
        'token': token,
        'user': {
            'id': user.id,
            'name': user.name,
            'email': user.email
        }
    }), 200


# --- STUDENT PROFILE ENDPOINTS ---

@app.route('/api/student/profile', methods=['GET'])
@token_required
def get_profile(current_user):
    return jsonify({
        'id': current_user.id,
        'name': current_user.name,
        'email': current_user.email,
        'dob': current_user.dob,
        'age': current_user.age,
        'gender': current_user.gender,
        'phone': current_user.phone,
        'date_created': current_user.date_created.strftime("%B %d, %Y"),
        'enrolled_count': len(current_user.courses)
    }), 200


@app.route('/api/student/profile', methods=['PUT'])
@token_required
def update_profile(current_user):
    data = request.get_json()
    if not data:
        return jsonify({'message': 'Missing update fields'}), 400
        
    name = data.get('name')
    phone = data.get('phone')
    
    if not name or not phone:
        return jsonify({'message': 'Name and phone fields are required.'}), 400
        
    current_user.name = name
    current_user.phone = phone
    db.session.commit()
    
    return jsonify({'message': 'Profile updated successfully!'}), 200


@app.route('/api/student/password', methods=['PUT'])
@token_required
def change_password(current_user):
    data = request.get_json()
    if not data:
        return jsonify({'message': 'Missing password inputs'}), 400
        
    current_password = data.get('current_password')
    new_password = data.get('new_password')
    confirm_password = data.get('confirm_password')
    
    if not all([current_password, new_password, confirm_password]):
        return jsonify({'message': 'All password fields are required.'}), 400
        
    if not bcrypt.check_password_hash(current_user.password, current_password):
        return jsonify({'message': 'Current password is incorrect.'}), 400
        
    if new_password != confirm_password:
        return jsonify({'message': 'New passwords do not match.'}), 400
        
    if len(new_password) < 6:
        return jsonify({'message': 'New password must be at least 6 characters long.'}), 400
        
    current_user.password = bcrypt.generate_password_hash(new_password).decode('utf-8')
    db.session.commit()
    
    return jsonify({'message': 'Password updated successfully!'}), 200


# --- COURSE REGISTRATION ENDPOINTS ---

@app.route('/api/courses', methods=['GET'])
@token_required
def get_courses(current_user):
    all_courses = Course.query.all()
    courses_list = []
    
    for course in all_courses:
        courses_list.append({
            'id': course.id,
            'code': course.code,
            'name': course.name,
            'instructor': course.instructor,
            'credits': course.credits,
            'description': course.description,
            'is_enrolled': course in current_user.courses
        })
        
    return jsonify(courses_list), 200


@app.route('/api/courses/enroll/<int:course_id>', methods=['POST'])
@token_required
def enroll_course(current_user, course_id):
    course = db.session.get(Course, course_id)
    if not course:
        return jsonify({'message': 'Course not found.'}), 404
        
    if course in current_user.courses:
        return jsonify({'message': f'Already enrolled in {course.name}.'}), 400
        
    current_user.courses.append(course)
    db.session.commit()
    
    return jsonify({'message': f'Successfully enrolled in {course.name}!'}), 200


@app.route('/api/courses/drop/<int:course_id>', methods=['POST'])
@token_required
def drop_course(current_user, course_id):
    course = db.session.get(Course, course_id)
    if not course:
        return jsonify({'message': 'Course not found.'}), 404
        
    if course not in current_user.courses:
        return jsonify({'message': f'Not enrolled in {course.name}.'}), 400
        
    current_user.courses.remove(course)
    db.session.commit()
    
    return jsonify({'message': f'Successfully dropped {course.name}.'}), 200


# --- SWAGGER API DOCS PAGE ---

from flask_swagger_ui import get_swaggerui_blueprint

openapi_spec = {
    "openapi": "3.0.0",
    "info": {
        "title": "EduManage Student Portal API",
        "description": "Standard decoupled REST API endpoints for authenticating students, updating settings records, and listing or enrolling in deep learning and machine learning courses.",
        "version": "1.0.0"
    },
    "servers": [
        {
            "url": "http://127.0.0.1:5000",
            "description": "Local Development Server"
        }
    ],
    "paths": {
        "/api/auth/signup": {
            "post": {
                "tags": ["Authentication"],
                "summary": "Register a new student account",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "name": { "type": "string", "example": "Rashmika B" },
                                    "email": { "type": "string", "example": "rashmika@example.com" },
                                    "password": { "type": "string", "example": "password123" },
                                    "dob": { "type": "string", "format": "date", "example": "2004-10-15" },
                                    "gender": { "type": "string", "example": "Female" },
                                    "phone": { "type": "string", "example": "9876543210" }
                                },
                                "required": ["name", "email", "password", "dob", "gender", "phone"]
                            }
                        }
                    }
                },
                "responses": {
                    "201": {
                        "description": "Created successfully",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "message": { "type": "string", "example": "Student registered successfully!" }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        },
        "/api/auth/login": {
            "post": {
                "tags": ["Authentication"],
                "summary": "Authenticate student & generate JWT token",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "email": { "type": "string", "example": "rashmika@example.com" },
                                    "password": { "type": "string", "example": "password123" }
                                },
                                "required": ["email", "password"]
                            }
                        }
                    }
                },
                "responses": {
                    "200": {
                        "description": "Successful login",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "token": { "type": "string", "example": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..." },
                                        "user": {
                                            "type": "object",
                                            "properties": {
                                                "id": { "type": "integer", "example": 1 },
                                                "name": { "type": "string", "example": "Rashmika B" },
                                                "email": { "type": "string", "example": "rashmika@example.com" }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        },
        "/api/student/profile": {
            "get": {
                "tags": ["Student Profile"],
                "summary": "Retrieve authenticated student details",
                "security": [{ "BearerAuth": [] }],
                "responses": {
                    "200": {
                        "description": "Profile loaded successfully",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "id": { "type": "integer", "example": 1 },
                                        "name": { "type": "string", "example": "Rashmika B" },
                                        "email": { "type": "string", "example": "rashmika@example.com" },
                                        "dob": { "type": "string", "example": "2004-10-15" },
                                        "age": { "type": "integer", "example": 21 },
                                        "gender": { "type": "string", "example": "Female" },
                                        "phone": { "type": "string", "example": "9876543210" },
                                        "date_created": { "type": "string", "example": "May 18, 2026" },
                                        "enrolled_count": { "type": "integer", "example": 2 }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "put": {
                "tags": ["Student Profile"],
                "summary": "Update student personal details",
                "security": [{ "BearerAuth": [] }],
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "name": { "type": "string", "example": "Rashmika Balakrishnan" },
                                    "phone": { "type": "string", "example": "9876543211" }
                                },
                                "required": ["name", "phone"]
                            }
                        }
                    }
                },
                "responses": {
                    "200": {
                        "description": "Profile updated successfully",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "message": { "type": "string", "example": "Profile updated successfully!" }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        },
        "/api/student/password": {
            "put": {
                "tags": ["Student Profile"],
                "summary": "Change and hash password",
                "security": [{ "BearerAuth": [] }],
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "current_password": { "type": "string", "example": "password123" },
                                    "new_password": { "type": "string", "example": "newpassword123" },
                                    "confirm_password": { "type": "string", "example": "newpassword123" }
                                },
                                "required": ["current_password", "new_password", "confirm_password"]
                            }
                        }
                    }
                },
                "responses": {
                    "200": {
                        "description": "Password updated successfully",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "message": { "type": "string", "example": "Password updated successfully!" }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        },
        "/api/courses": {
            "get": {
                "tags": ["Courses"],
                "summary": "Get catalog of available courses & enrollment state",
                "security": [{ "BearerAuth": [] }],
                "responses": {
                    "200": {
                        "description": "Course catalog fetched successfully",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "array",
                                    "items": {
                                        "type": "object",
                                        "properties": {
                                            "id": { "type": "integer", "example": 1 },
                                            "code": { "type": "string", "example": "AI-101" },
                                            "name": { "type": "string", "example": "Introduction to Artificial Intelligence" },
                                            "instructor": { "type": "string", "example": "Dr. Alice Smith" },
                                            "credits": { "type": "integer", "example": 3 },
                                            "description": { "type": "string", "example": "Learn the fundamental concepts of AI..." },
                                            "is_enrolled": { "type": "boolean", "example": False }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        },
        "/api/courses/enroll/{course_id}": {
            "post": {
                "tags": ["Courses"],
                "summary": "Enroll in a course",
                "security": [{ "BearerAuth": [] }],
                "parameters": [
                    {
                        "name": "course_id",
                        "in": "path",
                        "required": True,
                        "schema": { "type": "integer" },
                        "example": 2
                    }
                ],
                "responses": {
                    "200": {
                        "description": "Enrolled successfully",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "message": { "type": "string", "example": "Successfully enrolled in Machine Learning Essentials!" }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        },
        "/api/courses/drop/{course_id}": {
            "post": {
                "tags": ["Courses"],
                "summary": "Drop a course",
                "security": [{ "BearerAuth": [] }],
                "parameters": [
                    {
                        "name": "course_id",
                        "in": "path",
                        "required": True,
                        "schema": { "type": "integer" },
                        "example": 2
                    }
                ],
                "responses": {
                    "200": {
                        "description": "Dropped successfully",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "message": { "type": "string", "example": "Successfully dropped Machine Learning Essentials." }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    },
    "components": {
        "securitySchemes": {
            "BearerAuth": {
                "type": "http",
                "scheme": "bearer",
                "bearerFormat": "JWT"
            }
        }
    }
}

@app.route('/api/openapi.json')
def openapi_json():
    return jsonify(openapi_spec)

# Configure Swagger UI Blueprint using flask-swagger-ui
SWAGGER_URL = '/api/docs'
API_URL = '/api/openapi.json'

swaggerui_blueprint = get_swaggerui_blueprint(
    SWAGGER_URL,
    API_URL,
    config={
        'app_name': "EduManage Student Portal API"
    }
)
app.register_blueprint(swaggerui_blueprint, url_prefix=SWAGGER_URL)


# Seeding and startup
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
