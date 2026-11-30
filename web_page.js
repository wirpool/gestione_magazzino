const BASE_URL = window.location.origin;
let products = [];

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
        const response = await fetch(`${BASE_URL}/api/products`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const data = await response.json();
        products = data;
        
        if (!Array.isArray(data) || data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;padding:40px;color:#666;">Nessun prodotto nel magazzino. <a href="#" onclick="showSection(\\'add-product\\'); return false;" style="color:#667eea;">Aggiungi il tuo primo prodotto</a></td></tr>';
            return;
        }
        tbody.innerHTML = data.map(product => '<tr><td>' + product.id + '</td><td>' + escapeHtml(product.name) + '</td><td>' + product.quantity + '</td><td>' + product.price.toFixed(2) + '</td><td>' + product.value.toFixed(2) + '</td><td>' + escapeHtml(product.description || '') + '</td></tr>').join('');
    } catch (error) {
        console.error('Errore caricamento prodotti:', error);
        tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;padding:40px;color:#dc3545;">Errore nel caricamento dei prodotti.<br>Assicurati che il server web sia attivo.<br><small style="color:#999;">' + error.message + '</small></td></tr>';
    }
}

document.getElementById('add-product-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    const data = { name: formData.get('name').trim(), quantity: parseInt(formData.get('quantity') || 0), price: parseFloat(formData.get('price') || 0), description: formData.get('description').trim() };
    
    try {
        const response = await fetch(`${BASE_URL}/api/add_product`, { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams({ name: data.name, quantity: data.quantity, price: data.price, description: data.description || '' }) });
        const result = await response.json();
        if (result.success) { document.getElementById('add-product-form').reset(); showToast('Prodotto aggiunto con ID: ' + result.id, 'success'); loadProducts(); }
        else showToast(result.error || 'Errore aggiunta prodotto', 'error');
    } catch (error) { console.error('Errore:', error); showToast('Errore connessione. Controlla che il server sia attivo.', 'error'); }
});

document.getElementById('search-input').addEventListener('input', async (e) => {
    const term = e.target.value.trim();
    if (term.length < 2) { loadProducts(); return; }
    try {
        const response = await fetch(`${BASE_URL}/api/products?q=${encodeURIComponent(term)}`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const data = await response.json();
        const tbody = document.querySelector('#products-table tbody');
        if (!tbody) return;
        if (!Array.isArray(data) || data.length === 0) tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;padding:40px;color:#666;">Nessun prodotto trovato</td></tr>';
        else tbody.innerHTML = data.map(product => '<tr><td>' + product.id + '</td><td>' + escapeHtml(product.name) + '</td><td>' + product.quantity + '</td><td>' + product.price.toFixed(2) + '</td><td>' + product.value.toFixed(2) + '</td><td>' + escapeHtml(product.description || '') + '</td></tr>').join('');
    } catch (error) { console.error('Errore ricerca:', error); }
});

function escapeHtml(text) { if (!text) return ''; return String(text).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;'); }

// Carica i prodotti quando la pagina è pronta
document.addEventListener('DOMContentLoaded', loadProducts);