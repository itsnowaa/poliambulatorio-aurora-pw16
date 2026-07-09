
document.addEventListener("DOMContentLoaded", () => {
    loadSpecializzazioniPerRegistrazione();
    toggleCampiRuolo();         /* i campi dei pazienti sono hidden, all'avvio il ruolo di default è paziente e quindi i suoi campi sarebbero invisibili */

    document.getElementById("login-form")?.addEventListener("submit", handleLogin);
    document.getElementById("registra-form")?.addEventListener("submit", handleRegistrazione);
    document.getElementById("registra-ruolo")?.addEventListener("change", toggleCampiRuolo);
    document.getElementById("logout-btn")?.addEventListener("click", logout);
});

async function loadSpecializzazioniPerRegistrazione() {
    const select = document.getElementById("registra-specializzazione-id");
    if(!select) return;

    const specializzazioni = await apiFetch("/api/specializzazioni", { auth: false });
    select.innerHTML = specializzazioni
    .map((s) => `<option value="${s.id}">${s.nome}</option>`)
    .join("");
}



async function handleLogin(event) {
    event.preventDefault();
    
    const email = document.getElementById("login-email").value;
    const password = document.getElementById("login-password").value;
    const errore = document.getElementById("login-errore");

    try {
        const { access_token, ruolo } = await login(email, password);
        setSession(access_token, ruolo);
        window.location.href = ruolo === "dottore" ? "dottore.html" : "paziente.html";
    }
    catch (err){
        errore.textContent = err.message;
    }
}

async function handleRegistrazione(event) {
    event.preventDefault();

    const ruolo = document.getElementById("registra-ruolo").value
    const errore = document.getElementById("registra-errore");
    const dati_comuni = {
        email: document.getElementById("registra-email").value,
        full_name: document.getElementById("registra-full-name").value,
        password: document.getElementById("registra-password").value,
    };

    const payload =
        ruolo === "paziente"
        ? {
            ...dati_comuni,
            data_di_nascita: document.getElementById("registra-data-nascita").value,
            telefono: document.getElementById("registra-telefono").value.replace(/\s+/g, ""),
            codice_fiscale: document.getElementById("registra-codice-fiscale").value,
        }
        : {
            ...dati_comuni,
            id_specializzazione: Number(document.getElementById("registra-specializzazione-id").value),
            licenza: document.getElementById("registra-licenza").value,
            biografia: document.getElementById("registra-biografia").value,
        }
       
        if (!/^[a-zA-ZÀ-ÿ\s'-]+$/.test(dati_comuni.full_name)) {
            errore.textContent = "Il nome deve contenere solo lettere";
            return;
        }

        if (ruolo === "paziente" && !/^\d+$/.test(payload.telefono)) {      
            errore.textContent = "Il numero di telefono deve contenere solo cifre";
            return;
        }

        if (ruolo === "paziente" && (payload.telefono.length < 5 || payload.telefono.length > 30)){
            errore.textContent = "Il numero di telefono deve essere tra 5 e 30 cifre";
            return;
        }


    const url = ruolo === "paziente"
    ? "/api/auth/registra/paziente"
    : "/api/auth/registra/dottore";

    try {
        await apiFetch(url, {method: "POST", body: payload, auth: false });
        const { access_token, ruolo: ruoloOut } = await login(payload.email, payload.password);
        setSession(access_token, ruoloOut);
        window.location.href = ruoloOut === "dottore" ? "dottore.html" : "paziente.html";
    }
    catch (err){
        errore.textContent = err.message;
    }
}



function toggleCampiRuolo(){
    const guard = document.getElementById("registra-ruolo");    /* Senza il guard, quando auth.js viene caricato su paziente/dottore.html sarebbe poi ruolo = null.value -> TypeError */
    if (!guard) return;
    const ruolo = guard.value;

    document.getElementById("campi-paziente").hidden = ruolo !== "paziente";
    document.getElementById("campi-dottore").hidden = ruolo !== "dottore";
}


function logout(){
    clearSession();
    window.location.href = "index.html";
}


function requireRuolo(ruoloAtteso){

    if (getToken() === null || getRuolo() !== ruoloAtteso){
        window.location.href = "index.html";
    }

}