# EduManage - Decoupled Student Management Web Application

A professional, modern decoupled full-stack application. It features a standalone **Python Flask REST API** backend powered by JWT Token Authentication and SQLite, and a modular **Vanilla HTML/CSS/JS Static Portal** frontend with responsive glassmorphic interfaces and theme-adaptive **Chart.js** data visualizations.

---

## 🏗️ Decoupled Architecture

By decoupling the frontend from Flask's monolithic Jinja templates, the portal now runs as a high-performance **Single Page / Multi-Page Static App** communicating asynchronously with the backend server via a secured REST API.

```
/WEB APPLICATION
├── backend/                  # Standalone Python REST API Server
│   ├── app.py                # Flask Server (JWT, CORS, SQLite seeding, Swagger docs)
│   ├── requirements.txt      # Dependencies (Flask, CORS, PyJWT, Bcrypt)
│   └── database.db           # SQLite database
│
└── frontend/                 # Decoupled Static Frontend Web Server
    ├── css/
    │   └── style.css         # Glassmorphic Dark/Light CSS design
    ├── js/
    │   ├── config.js         # REST API global host variable
    │   ├── auth.js           # JWT storing, token header injects & route guards
    │   ├── dashboard.js      # dynamic profile data & interactive Chart.js line graph
    │   ├── courses.js        # dynamically listing and enrolling in courses inline
    │   └── settings.js       # Personal info updates & Bcrypt password changes
    ├── index.html            # Public Landing Page
    ├── login.html            # Secure Login Portal
    ├── signup.html           # Secure Signup Portal
    ├── dashboard.html        # Interactive Student Dashboard
    ├── profile.html          # Student Profile Details Page
    ├── settings.html         # Profile Settings and Security Page
    └── courses.html          # Dynamic Course Enrollment Catalog Page
```

---

## 🚀 How to Run the Application

Follow these two simple steps to run both the Backend REST API and the Frontend Web Server:

### 🐍 Step 1: Start the Backend REST API Server
The backend handles authentication (JWT generation), database queries, and student actions. It runs on **Port 5000**.

1. Open your terminal in the root directory: `c:\Users\RASHMIKA B\OneDrive\Desktop\WEB APPLICATION`
2. Start the backend using our stable Python 3.10 virtual environment:
   ```powershell
   .venv310\Scripts\python backend\app.py
   ```
3. The REST API is now live at: **[http://127.0.0.1:5000](http://127.0.0.1:5000)**
4. **Interactive Swagger-like API Docs**: View and inspect all REST endpoints directly at: **[http://127.0.0.1:5000/api/docs](http://127.0.0.1:5000/api/docs)**

---

### 🌐 Step 2: Start the Frontend Static Web Server
The frontend is a static site serving HTML/JS/CSS assets. It needs a web server to bypass CORS filesystem security and communicate with the backend. It runs on **Port 8000**.

1. Open a **second terminal** in the root project directory: `c:\Users\RASHMIKA B\OneDrive\Desktop\WEB APPLICATION`
2. Start a lightweight static server using Python's built-in module:
   ```powershell
   .venv310\Scripts\python -m http.server 8000 --directory frontend
   ```
3. Open your browser and navigate to: **[http://localhost:8000/index.html](http://localhost:8000/index.html)**
4. Explore the application (Sign Up -> Login -> Dashboard -> Course Catalog -> Settings -> Logout)!

---

## 🔒 Security Features
- **Token Authorization**: Secure stateless sessions using client-side **JSON Web Tokens (JWT)** valid for 24 hours.
- **Passwords**: Fully hashed and verified via **Bcrypt** on the database level.
- **CORS Integration**: Enabled selectively to secure communications between Frontend (`http://localhost:8000`) and Backend (`http://127.0.0.1:5000`).
