const BASE_URL = window.location.origin;
const SECRET_CODE = new URLSearchParams(window.location.search).get('k') || '';
let products = [];
let formFields = [];

// Funzione per creare i campi del form
async function loadFormFields() {
    try {
        const url = SECRET_CODE ? `${BASE_URL}/api/fields?k=${encodeURIComponent(SECRET_CODE)}` : `${BASE_URL}/api/fields`;
        const response = await fetch(url);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const data = await response.json();
        formFields = data.fields || [];
        
        const container = document.getElementById('dynamic-fields');
        if (!container) {
            console.error('Container dynamic-fields non trovato');
            return;
        }
        
        // Genera i campi del form in base ai campi ricevuti
        let html = '';
        for (const field of formFields) {
            const fieldName = field.charAt(0).toUpperCase() + field.slice(1);
            let label = fieldName;
            let inputType = 'text';
            let placeholder = fieldName;
            let required = false;
            
            // Traduzioni specifiche
            if (field === 'nome') {
                label = 'Nome Prodotto';
                placeholder = 'Nome prodotto';
                required = true;
            } else if (field === 'quantità') {
                label = 'Quantità';
                inputType = 'number';
                placeholder = 'Quantità';
                required = true;
            } else if (field === 'prezzo') {
                label = 'Prezzo (€)';
                inputType = 'number';
                placeholder = 'Prezzo';
                required = true;
            } else if (field === 'codice') {
                label = 'Codice';
                placeholder = 'Codice prodotto';
            } else if (field === 'descrizione') {
                label = 'Descrizione';
                inputType = 'textarea';
                placeholder = 'Descrizione';
            }
            
            if (inputType === 'textarea') {
                html += `<div class="form-group"><label for="${field}">${label}</label><textarea id="${field}" name="${field}" rows="2" placeholder="${placeholder}"></textarea></div>`;
            } else {
                html += `<div class="form-group"><label for="${field}">${label}</label><input type="${inputType}" id="${field}" name="${field}" ${required ? 'required' : ''} placeholder="${placeholder}"></div>`;
            }
        }
        
        container.innerHTML = html;
    } catch (error) {
        console.error('Errore caricamento campi form:', error);
        const container = document.getElementById('dynamic-fields');
        if (container) {
            container.innerHTML = '<p style="color: #dc3545;">Errore nel caricamento dei campi del form. Assicurati che il server sia attivo.</p>';
        }
    }
}

function showSection(sectionId) {
    document.querySelectorAll('.section').forEach(sec => sec.classList.remove('active'));
    document.querySelectorAll('.menu-bar button').forEach(btn => btn.classList.remove('active'));
    document.getElementById(sectionId).classList.add('active');
    const buttons = document.querySelectorAll('.menu-bar button');
    if (sectionId === 'add-product') buttons[0].classList.add('active');
    else if (sectionId === 'view-products') { buttons[1].classList.add('active'); loadProducts(); }
}

function showToast(message, type = 'success') {
    const statusBar = document.getElementById('status-bar');
    statusBar.textContent = message;
    statusBar.style.background = type === 'success' ? '#28a745' : '#dc3545';
    setTimeout(() => { statusBar.style.background = '#333'; }, 3000);
}

async function loadProducts() {
    const tbody = document.querySelector('#products-table tbody');
    if (!tbody) {
        console.error('Table tbody non trovato');
        return;
    }
    
    try {
        const url = SECRET_CODE ? `${BASE_URL}/api/products?k=${encodeURIComponent(SECRET_CODE)}` : `${BASE_URL}/api/products`;
        const response = await fetch(url);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const data = await response.json();
        products = data;
        
        if (!Array.isArray(data) || data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;padding:40px;color:#666;">Nessun prodotto nel magazzino. <a href="#" onclick="showSection(\'add-product\'); return false;" style="color:#667eea;">Aggiungi il tuo primo prodotto</a></td></tr>';
            return;
        }
        tbody.innerHTML = data.map(productRow).join('');
    } catch (error) {
        console.error('Errore caricamento prodotti:', error);
        tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;padding:40px;color:#dc3545;">Errore nel caricamento dei prodotti.<br>Assicurati che il server web sia attivo.<br><small style="color:#999;">' + error.message + '</small></td></tr>';
    }
}

document.getElementById('add-product-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    
    // Costruisci l'oggetto dati inviando tutti i campi ricevuti
    const data = {};
    for (const [key, value] of formData.entries()) {
        data[key] = value.trim();
    }
    
    try {
        // Aggiungi il secret code all'URL se presente
        const url = SECRET_CODE ? `${BASE_URL}/api/add_product?k=${encodeURIComponent(SECRET_CODE)}` : `${BASE_URL}/api/add_product`;
        // Invia i dati come JSON
        const response = await fetch(url, { 
            method: 'POST', 
            headers: { 'Content-Type': 'application/json' }, 
            body: JSON.stringify(data) 
        });
        const result = await response.json();
        if (result.success) { 
            document.getElementById('add-product-form').reset(); 
            showToast('Prodotto aggiunto con ID: ' + result.id, 'success'); 
            loadProducts(); 
        }
        else showToast(result.error || 'Errore aggiunta prodotto', 'error');
    } catch (error) { 
        console.error('Errore:', error); 
        showToast('Errore connessione. Controlla che il server sia attivo.', 'error'); 
    }
});

document.getElementById('search-input').addEventListener('input', async (e) => {
    const term = e.target.value.trim();
    if (term.length < 2) { loadProducts(); return; }
    try {
        const url = SECRET_CODE ? `${BASE_URL}/api/products?q=${encodeURIComponent(term)}&k=${encodeURIComponent(SECRET_CODE)}` : `${BASE_URL}/api/products?q=${encodeURIComponent(term)}`;
        const response = await fetch(url);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const data = await response.json();
        const tbody = document.querySelector('#products-table tbody');
        if (!tbody) return;
        if (!Array.isArray(data) || data.length === 0) tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;padding:40px;color:#666;">Nessun prodotto trovato</td></tr>';
        else tbody.innerHTML = data.map(productRow).join('');
    } catch (error) { console.error('Errore ricerca:', error); }
});

function escapeHtml(text) { if (!text) return ''; return String(text).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;'); }

function productRow(product) {
    return '<tr><td>' + (product.id || '') + '</td><td>' + escapeHtml(product.nome || '') + '</td><td>' + (product['quantità'] || 0) + '</td><td>' + Number(product.prezzo || 0).toFixed(2) + '</td><td>' + Number(product.valore || 0).toFixed(2) + '</td><td>' + escapeHtml(product.descrizione || '') + '</td></tr>';
}

// Carica i campi del form e i prodotti quando la pagina è pronta
document.addEventListener('DOMContentLoaded', () => {
    loadFormFields();
    loadProducts();
});