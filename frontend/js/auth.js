// Utility functions for auth, route protection, and API requests

function getToken() {
    return localStorage.getItem('token');
}

function getUser() {
    const userStr = localStorage.getItem('user');
    return userStr ? JSON.parse(userStr) : null;
}

// Redirect if user is not authenticated
function requireAuth() {
    if (!getToken()) {
        window.location.href = 'login.html';
    }
}

// Redirect to dashboard if user is already authenticated (for login/signup/index pages)
function requireGuest() {
    if (getToken()) {
        window.location.href = 'dashboard.html';
    }
}

// Global dynamic fetch wrapper that automatically handles Bearer token injection and 401 redirects
async function apiRequest(endpoint, options = {}) {
    const token = getToken();
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers
    };
    
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            ...options,
            headers
        });
        
        if (response.status === 401) {
            // Unauthorized / Token expired -> clear credentials and redirect to login
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            window.location.href = 'login.html';
            return null;
        }
        
        return response;
    } catch (error) {
        console.error("API Request Error:", error);
        showFlash("Unable to connect to the backend server.", "error");
        throw error;
    }
}

// Client-side Toast/Flash Alerts system
function showFlash(message, category = 'info') {
    const container = document.querySelector('.flash-container');
    if (!container) return;
    
    // Clear existing alert if desired, or let them stack
    const alert = document.createElement('div');
    alert.className = `alert alert-${category}`;
    alert.innerHTML = `
        ${message}
        <span class="close-btn" onclick="this.parentElement.style.display='none';">&times;</span>
    `;
    container.appendChild(alert);
    
    // Smooth auto-dismiss
    setTimeout(() => {
        alert.style.opacity = '0';
        setTimeout(() => alert.remove(), 500);
    }, 4000);
}

// Logout handler
function logoutUser() {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    window.location.href = 'index.html';
}

// Setup common interactions (like global dark mode toggle)
document.addEventListener('DOMContentLoaded', () => {
    // Light/Dark mode state management
    const toggle = document.querySelector('#checkbox');
    const toggleInline = document.querySelector('.dark-mode-toggle-inline');
    
    const currentTheme = localStorage.getItem('theme') || 'dark';
    document.documentElement.setAttribute('data-theme', currentTheme);
    
    if (toggle) {
        toggle.checked = (currentTheme === 'dark');
        toggle.addEventListener('change', (e) => {
            const theme = e.target.checked ? 'dark' : 'light';
            document.documentElement.setAttribute('data-theme', theme);
            localStorage.setItem('theme', theme);
        });
    }

    if (toggleInline) {
        toggleInline.checked = (currentTheme === 'dark');
        toggleInline.addEventListener('change', (e) => {
            const theme = e.target.checked ? 'dark' : 'light';
            document.documentElement.setAttribute('data-theme', theme);
            localStorage.setItem('theme', theme);
            if (toggle) toggle.checked = e.target.checked;
        });
    }
});
