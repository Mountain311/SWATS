// Main JS for shared logic
const API_BASE = '';

async function apiCall(endpoint, method = 'GET', body = null) {
    const token = localStorage.getItem('access_token');
    const headers = {
        'Content-Type': 'application/json'
    };
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }

    const config = {
        method,
        headers,
    };

    if (body) {
        config.body = JSON.stringify(body);
    }

    const response = await fetch(`${API_BASE}${endpoint}`, config);
    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.message || data.description || 'API Error');
    }

    return data;
}

function logout() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user_role');
    window.location.href = '/login';
}

function checkAuth() {
    const token = localStorage.getItem('access_token');
    if (!token && window.location.pathname !== '/login' && window.location.pathname !== '/') {
        window.location.href = '/login';
    }
    updateNav();
}

function updateNav() {
    const navLinks = document.getElementById('navLinks');
    const userInfo = document.getElementById('userInfo');
    const token = localStorage.getItem('access_token');
    const role = localStorage.getItem('user_role');

    const path = window.location.pathname;
    if (path === '/login' || path === '/') {
        navLinks.innerHTML = '';
        userInfo.innerHTML = '';
        return;
    }

    if (token) {
        let links = '';
        if (role === 'STUDENT') {
            links += '<a href="/dashboard">Dashboard</a>';
            links += '<a href="/survey">Survey</a>';
        } else if (role === 'DIRECTOR' || role === 'OFFICER') {
            links += '<a href="/dashboard">Dashboard</a>';
        }

        if (role === 'OFFICER') {
            links += '<a href="/analytics">Risk Analytics</a>';
            links += '<a href="/admin">Admin</a>';
        }

        if (role === 'DIRECTOR') {
            links += '<a href="/academic-analytics">Academic Analytics</a>';
            links += '<a href="/analytics">Risk Analytics</a>';
            links += '<a href="/enrollment">Enrollment</a>';
        }

        if (role === 'STAFF') {
            links += '<a href="/leader">My Modules</a>';
        }

        navLinks.innerHTML = links;
        userInfo.innerHTML = `<button onclick="logout()" style="padding: 0.5rem 1rem; font-size: 0.9rem;">Logout</button>`;
    } else {
        navLinks.innerHTML = '';
        userInfo.innerHTML = '';
    }
}

document.addEventListener('DOMContentLoaded', checkAuth);
