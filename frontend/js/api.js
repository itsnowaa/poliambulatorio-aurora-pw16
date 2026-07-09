const API_BASE = "http://127.0.0.1:8000";

function getRuolo(){
    return localStorage.getItem("ruolo");
}

function getToken(){
    return localStorage.getItem("token");
}

function setSession(token, ruolo){
    localStorage.setItem("token", token);
    localStorage.setItem("ruolo", ruolo);
}

function clearSession(){
    localStorage.removeItem("token");
    localStorage.removeItem("ruolo");
}

async function apiFetch(path, {method = "GET", body, auth = true} = {}) {
    const headers = {};
    if (body !== undefined) headers["Content-Type"] = "application/json";
    if (auth){
        const token = getToken();
        if (token) headers["Authorization"] = `Bearer ${token}`;
    }

    const response = await fetch(`${API_BASE}${path}`, {
        method,
        headers,
        body: body !== undefined ? JSON.stringify(body) : undefined,
    });

    if(!response.ok){
        const problem = await response.json().catch(() => null);
        const detail = problem?.detail;
        const message = Array.isArray(detail)
            ? detail.map(e => e.msg).join(", ")
            : detail ?? `Errore ${response.status}`;
        throw new Error(message);
    }
    
    if (response.status === 204) return null;

    return response.json();
}

async function login(email, password) {     /*  /api/me/login si aspetta un form OAuth2 application/x-www-form-urlencoded, non un JSON */
    const form = new URLSearchParams();
    form.set("username", email);     /* stesso limite di auth.py, il campo "username" si riferisce alla mail, è una limitazione di OAuth2PasswordRequestForm*/
    form.set("password", password);
    const response = await fetch(`${API_BASE}/api/auth/login`, {
        method: "POST",
        headers: { "Content-Type":"application/x-www-form-urlencoded"},
        body: form,
    });
    if(!response.ok){
        const problem = await response.json().catch(() => null);
        throw new Error(problem?.detail ?? "Credenziali non valide");
    }

    
    return response.json();
}