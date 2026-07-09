
document.addEventListener("DOMContentLoaded", init);

async function init() {
    requireRuolo("paziente"); 
    const me = await apiFetch("/api/auth/me", { auth: true });
    document.getElementById("nome-paziente").textContent = me.full_name;
    loadSpecializzazioni();
    loadMiePrenotazioni();
   
    document.getElementById("prenotazione-form")?.addEventListener("submit", handlePrenotazione);
}

let idDottoreAttuale = null;
let nomeDottoreAttuale = null;



async function loadSpecializzazioni() {     // Il paziente seleziona la specializzazione, e riceve la lista dei dottori di quell'ambito 

    const select = document.getElementById("seleziona-specializzazione");
    if (!select) return;

    const specializzazioni = await apiFetch("/api/specializzazioni", { auth: false });

    select.innerHTML = specializzazioni
    .map((s) => `<option value="${s.id}">${s.nome}</option>`)
    .join("");

    select.addEventListener("change", () => loadDottori(select.value));
    loadDottori(select.value);

    
}

async function loadMiePrenotazioni() {
    const mie_prenotazioni = await apiFetch("/api/appuntamenti/me", { auth: true });
    mostraPrenotazioni(mie_prenotazioni);
    
}

function mostraPrenotazioni(lista){

    const select = document.getElementById("appuntamenti-container");

    select.innerHTML = lista
    .map((a) => `<div class="card mb-2">
                    <div class="card-body d-flex justify-content-between align-items-center">
                        <div>
                            <strong>${a.disponibilita.data}</strong> ${a.disponibilita.orario_inizio.slice(0, 5)} – ${a.disponibilita.orario_fine.slice(0, 5)}<br>
                            <small class="text-muted">Dr. ${a.dottore.full_name} - ${a.motivo}</small>
                        </div>
                        <div class="d-flex align-items-center gap-2">
                            ${statusBadge(a.status)}
                            ${(a.status === "in attesa" || a.status === "confermato")
                                ? `<button onclick="handleAnnulla(${a.id})" class="btn btn-danger btn-sm">Annulla</button>`
                                : ""}
                            </div>
                    </div>
                </div>`  
    )
    .join("");

}


async function handleAnnulla(idAppuntamento){
    
    await apiFetch(`/api/appuntamenti/${idAppuntamento}/annulla`, {method: "PATCH", auth: true});
    loadMiePrenotazioni();

}

function statusBadge(status) {
    const classi = {
        "in attesa":  "bg-warning text-dark",
        "confermato": "bg-primary",
        "completato": "bg-success",
        "annullato":  "bg-danger",
    };
    return `<span class="badge text-uppercase ${classi[status] ?? "bg-secondary"}">${status}</span>`;
}


async function loadDottori(id) {

    const container = document.getElementById("lista-dottori");

    const lista_dottori = await apiFetch(`/api/dottori?id_specializzazione=${id}`, { auth: true });
    
    container.innerHTML = lista_dottori
    .map((d) => `<div class="col-md-4">
                    <div class="card">
                        <div class="card-body">
                            <h5 class="card-title">${d.full_name}</h5>
                            <button onclick="loadDisponibilita(${d.id}, '${d.full_name}')" class="btn btn-primary btn-sm">Vedi disponibilità</button>
                        </div>
                    </div>
                </div>`
                
            )
    .join("");
}

async function loadDisponibilita(idDottore, nomeDottore) {

    idDottoreAttuale = idDottore;
    nomeDottoreAttuale = nomeDottore;

    document.getElementById("sezione-disponibilita").hidden = false;
    document.getElementById("disponibilita-nome-dottore").textContent = nomeDottore;

    const dottore_disponibilita = await apiFetch(`/api/dottori/${idDottore}/disponibilita`, { auth: true });

    selezionaPosto(dottore_disponibilita);

}

function selezionaPosto(posti){
    const container = document.getElementById("disponibilita-container");
    const prenotazione = document.getElementById("prenotazione-form");

    const posti_liberi = posti.filter((posto) => !posto.prenotato);
    if (posti_liberi.length === 0){
        container.innerHTML = "<p class='text-muted'>Nessun posto disponibile nei prossimi giorni.</p>";
        prenotazione.hidden = true;
        return;
    }

    const perData = {};
    for (const posto of posti_liberi){
        (perData[posto.data] ??= []).push(posto);
    }

    container.innerHTML = Object.entries(perData)
    .map(
    ([data, postoGiorno]) =>    `<div class="posto-giorno">
                                    <strong>${data}</strong>
                                        <div class="posto-buttons">
                                            ${postoGiorno
                                                .map((posto) => `
                                                    <button type="button" class="btn btn-outline-primary btn-sm slot-btn" data-posto-id="${posto.id}">
                                                        ${posto.orario_inizio.slice(0, 5)}  
                                                    </button>`
                                                )
                                                .join("")}  
                                        </div>
                                </div>`     //  orario_inizio è nel formato: ore:min:sec(HH:MM:SS), slice(0,5) -> ore:min(HH:MM)       
                                
    )
    .join("");         

    container.querySelectorAll(".slot-btn").forEach((button) => {
        button.addEventListener("click", () => {
            document.getElementById("prenotazione-id").value = button.dataset.postoId;
            prenotazione.hidden = false;

        });
    });

}

async function handlePrenotazione(event){
    event.preventDefault();

    const errore = document.getElementById("prenotazione-errore");

    const payload = {
        id_disponibilita: Number(document.getElementById("prenotazione-id").value),
        motivo: document.getElementById("prenotazione-motivo").value,
    }

        
    try {
        await apiFetch("/api/appuntamenti", {method: "POST", body: payload, auth: true});
        document.getElementById("prenotazione-form").hidden = true;
        loadMiePrenotazioni();        
        if(idDottoreAttuale) loadDisponibilita(idDottoreAttuale, nomeDottoreAttuale); // Ricarica le disponibilita in modo che quella appena prenotata non sia disponibile tra quelle prenotabili 
    }
    catch (err) {
        errore.textContent = err.message;
    }

}