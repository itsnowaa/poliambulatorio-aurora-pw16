
document.addEventListener("DOMContentLoaded", init);

async function init(){
    requireRuolo("dottore");
    const me = await apiFetch("/api/auth/me", { auth: true });
    document.getElementById("nome-dottore").textContent = me.full_name;
    loadAppuntamenti();

    document.getElementById("disponibilita-form")?.addEventListener("submit", handleAggiungiDisponibilita);

}

async function handleAggiungiDisponibilita(event) {
    event.preventDefault();

    const errore = document.getElementById("disponibilita-errore");
    const successo = document.getElementById("disponibilita-successo");

    const payload ={
        data: document.getElementById("disponibilita-data").value,
        orario_inizio: document.getElementById("disponibilita-orario-inizio").value.slice(0, 5),
        orario_fine: document.getElementById("disponibilita-orario-fine").value.slice(0, 5),
        durata: Number(document.getElementById("disponibilita-durata").value),
    }
    
    try {
        await apiFetch("/api/dottori/me/disponibilita", { method: "POST", body: payload, auth: true });
        successo.textContent = "Disponibilità aggiunta con successo";
        setTimeout(() => successo.textContent = "", 3000);
        errore.textContent = "";

    }
    catch (err) {
        errore.textContent = err.message;
        setTimeout(() => errore.textContent = "", 3000);
        successo.textContent = "";
    }
}

async function loadAppuntamenti() {

    const me_appuntamenti = await apiFetch("/api/appuntamenti/me", { auth: true });
    mostraAppuntamenti(me_appuntamenti);
    
}

function mostraAppuntamenti(appuntamenti){

    const container = document.getElementById("appuntamenti-container");

    container.innerHTML =`
    <div class="table-responsive">
        <table class="table table-bordered table-hover table-striped">
            <thead class="table-light">
                <tr>
                <th>Paziente</th><th>Data</th><th>Ora</th>
                <th>Motivo</th><th>Stato</th><th>Azioni</th>
                </tr>
            </thead>
            <tbody>
                ${appuntamenti
                .map(
                    (a) => `
                    <tr>
                        <td>${a.paziente.full_name}</td>
                        <td>${a.disponibilita.data}</td>
                        <td>${a.disponibilita.orario_inizio.slice(0, 5)}</td>
                        <td>${a.motivo}</td>
                        <td>${statusBadge(a.status)}</td>
                        <td>${azioniBottoni(a)}</td>
                    </tr>`
                )
                .join("")}
            </tbody>
        </table>
    </div>`;

    container.querySelectorAll("[data-action]").forEach((button) => {
    button.addEventListener("click", () => {
      const { action, id } = button.dataset;
      if (action === "annulla") handleAnnulla(Number(id));
      else handleCambioStatus(Number(id), action);
    });
  });
    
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

function azioniBottoni(appuntamento){
    if (appuntamento.status === "in attesa"){
        return `
        <div class="d-flex flex-column gap-1">
            <button data-action="confermato" data-id="${appuntamento.id}" class="btn btn-primary btn-sm me-1">Conferma</button>
            <button data-action="annulla" data-id="${appuntamento.id}" class="btn btn-danger btn-sm">Annulla</button>
        </div>`;
    }
    if (appuntamento.status === "confermato") {
        return `
        <div class="d-flex flex-column gap-1">
            <button data-action="completato" data-id="${appuntamento.id}" class="btn btn-success btn-sm me-1">Completa</button>
            <button data-action="annulla" data-id="${appuntamento.id}" class="btn btn-danger btn-sm">Annulla</button>
        </div>`;
    }
    return "—";  
}

async function handleCambioStatus(idAppuntamento, nuovoStatus) {
    await apiFetch(`/api/appuntamenti/${idAppuntamento}/status`, {
        method: "PATCH",
        body: {status : nuovoStatus},
        auth: true,
    });
   loadAppuntamenti();

}


async function handleAnnulla(idAppuntamento){
    
    await apiFetch(`/api/appuntamenti/${idAppuntamento}/annulla`, { method: "PATCH", auth: true });
    loadAppuntamenti();

}