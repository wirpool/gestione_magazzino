# Magazzino

## Scopo
Programma Python per la gestione di un magazzino: inserimento, ricerca, modifica, eliminazione e visualizzazione dei prodotti. Include un server web integrato per accedere ai dati da dispositivi mobili tramite QR code o indirizzo IP locale. I dati vengono salvati in file JSON per la persistenza tra le sessioni.

## Piattaforma e build
- **Python 3** con Tkinter, eseguibile su Linux/Windows
- Comando per l'esecuzione: `python3 main.py`
- Per il server web: il server parte automaticamente dal menu "Connessione Telefono" oppure da "Avvia/Arresta Server Web"

## Struttura
- main.py: punto di ingresso dell'applicazione
- warehouse_data.py: classe Warehouse per la gestione dei dati (caricamento/salvataggio JSON, campi personalizzati, gestione versione)
- warehouse_gui.py: classe WarehouseApp per l'interfaccia grafica principale con tabella, statistiche e menu
- phone_menu.py: menu di connessione telefono (QR, gestione dispositivi, server web)
- web_server.py: server HTTP integrato per la pagina web (ThreadedHTTPServer, WebServer)
- connections_manager.py: gestione delle connessioni dei dispositivi con persistenza JSON
- qr_generator.py: generazione di QR code per la connessione (modulo qrcode)
- add_product_dialog.py: finestra di dialogo per aggiungere prodotti (con campi personalizzati)
- edit_product_dialog.py: finestra di dialogo per modificare prodotti (con campi personalizzati)
- data_choice_dialog.py: finestra di dialogo per selezionare i campi visibili nella tabella
- web_page.html: pagina web principale (HTML) con form e tabella
- web_page.css: foglio di stile CSS per la pagina web (gradienti moderni, responsive)
- web_page.js: script JavaScript per la logica della pagina web (fetch API)
- web_add_product.html: pagina separata per l'inserimento prodotti con form completo
- warehouse_data.json: database locale in JSON per la persistenza dei dati (escluso dal repository)
- device_connections.json: file JSON per la persistenza delle connessioni dei dispositivi (escluso dal repository)
- PROGETTO.md: documentazione del progetto
- README.md: guida rapida all'uso

## Decisioni prese
- Database locale in JSON (warehouse_data.json) - dati persistenti tra le sessioni
- Interfaccia grafica moderna con Tkinter usando il tema 'clam'
- Campi prodotto personalizzabili tramite menu "Impostazioni > Scelta Dati"
- Campi sempre visibili: ID, nome, codice, quantità
- Campi aggiuntivi selezionabili: prezzo, valore, descrizione, marca, modello, peso, volume, categoria, scaffale, primo_scarico
- Gestione del valore totale del magazzino (quantità × prezzo)
- Server HTTP integrato per accesso web (porta 8080)
- Generazione QR code con IP locale per connessione semplice da smartphone
- QR code mostrato direttamente in una finestra dell'applicazione
- Gestione dispositivi connessi con persistenza JSON (device_connections.json)
- Repository GitHub privato
- Divisione per responsabilità: dati, GUI, menu telefono, server, gestione connessioni, finestre di dialogo separati
- Pagina web divisa in HTML, CSS e JS separati per mantenere le 300 righe come limite
- Server web usa ThreadedHTTPServer per gestire più richieste contemporaneamente
- allow_reuse_address = True come attributo di classe per evitare problemi di binding al riavvio
- server_close() chiamato dopo shutdown() per chiudere esplicitamente il socket
- **Form web sincronizzato**: i campi del form sono generati dinamicamente in base ai campi visibili configurati
- Aggiunto endpoint `GET /api/fields` che restituisce i campi visibili escludendo `id` e `valore`
- Modificato `web_page.html` per usare `<div id="dynamic-fields"></div>` al posto dei campi fissi
- Aggiornato `web_page.js` con `loadFormFields()` e invio JSON al POST
- Aggiornato `web_server.py` per ricevere JSON e salvare campi aggiuntivi

## Stato
Programma completo e funzionante con interfaccia grafica. Struttura ristrutturata in file separati per migliore leggibilità e manutenibilità. Aggiornato il sistema di connessione telefono:

- Server web avviato direttamente sull'IP locale del computer (es. 192.168.1.80)
- QR code generato con l'IP locale e mostrato direttamente nella finestra dell'applicazione
- Generazione QR code in thread separato per evitare blocchi dell'interfaccia
- Aggiunta finestra di caricamento durante generazione QR code
- Pagina web servita correttamente con percorsi assoluti (HTML, CSS, JS)
- Ridotta dimensione QR code da 330x330 a 165x165 pixel per performance
- Pagina web mostra messaggi di errore visibili se il server non è raggiungibile
- Aggiornato HTML/CSS/JS per gestire meglio gli errori di connessione
- Aggiunta ridimensionamento immagine QR code nella finestra di visualizzazione (max 300x300)
- Rimossi i comandi `os.startfile` e `xdg-open` che non funzionavano
- Se l'IP locale non può essere rilevato, viene mostrato un messaggio di errore

**Ottimizzazioni recenti (novembre 2026):**
- La finestra di caricamento viene ora mostrata IMMEDIATAMENTE quando si clicca su "Genera QR Code Web", PRIMA che il server web venga avviato
- Il server web viene avviato in modo asincrono in un thread separato per evitare blocchi dell'interfaccia
- Aggiunto `update_idletasks()` per forzare il rendering della finestra di caricamento
- Aggiunte due nuove funzioni: `_start_server_async()` e `_check_server_and_generate_qr()` per gestire l'avvio asincrono

**Modifiche recenti (dicembre 2026):**
- Rimossi i pulsanti di modifica dalla barra azioni
- Aggiunta funzionalità di modifica con doppio click sulla riga dell'articolo
- Quando si clicca due volte su una riga della tabella si apre una finestra di modifica editabile con tutte le informazioni dell'articolo selezionato
- Aggiunta scheda "About" nel menu principale con informazioni di copyright (© 2026 Wirpool) e licenza (GPL-3.0-or-later)

**Nuove funzionalità (2026):**
- Menu "Impostazioni" con voce "Scelta Dati" per personalizzare i campi visibili
- I campi visibili nella tabella principale sono selezionabili: ID, nome, codice, quantità sono sempre visibili, altri campi possono essere aggiunti/rimossi
- Nella finestra di modifica di ogni prodotto sono visibili tutti i campi impostabili tramite "Scelta Dati"
- Supporto per campi personalizzati: marca, modello, descrizione, peso, volume, categoria, scaffale, primo_scarico
- La finestra "Scelta Dati" ora ha un pulsante "Applica" che salva e applica le modifiche alla tabella
- I campi selezionati vengono salvati automaticamente nel file warehouse_data.json

**Correzione bug (dicembre 2026):**
- `allow_reuse_address = True` spostato come attributo di classe in `ThreadedHTTPServer` (ora funziona correttamente al riavvio del server)
- Aggiunto `self.server.server_close()` in `stop()` per chiudere esplicitamente il socket dopo lo shutdown
- Rimossa l'assegnazione `self.server.allow_reuse_address = True` che veniva fatta dopo la creazione e non aveva effetto
- Testato avvio/arresto/riavvio del server più volte di seguito senza errori "Address already in use"

**Correzione bug (dicembre 2026) - Interfaccia GUI:**
- La tabella si aggiorna correttamente quando i campi selezionati cambiano
- Supporto per il ridimensionamento della tabella con campi personalizzati
- Gestione delle colonne dinamiche con refresh della struttura della tabella

**Modifiche recenti (dicembre 2026):**
- La funzione `get_local_ip()` viene ora chiamata PRIMA di avviare il server web in entrambi i casi (`generate_qr_code` e `toggle_web_server`)
- Il server web è avviato direttamente sull'IP locale del computer (es. 192.168.1.80) invece che su `0.0.0.0`
- Se `get_local_ip()` restituisce `None`, il server non viene avviato e viene mostrato un messaggio di errore all'utente
- L'indirizzo IP locale viene calcolato una sola volta e usato sia per l'avvio del server che per il QR code e i messaggi
- Il messaggio di errore chiede all'utente di verificare la connessione di rete se l'IP non può essere determinato

**Correzione UX (dicembre 2026):**
- Esclusi campi calcolati automaticamente (`id` e `valore`) dalla finestra di aggiunta/modifica prodotti
- In "Aggiungi Prodotto": campi `id` e `valore` non vengono più mostrati (calcolati automaticamente)
- In "Modifica Prodotto": rimosso il campo di sola lettura per `id` e il campo per `valore`

**Formattazione valori (dicembre 2026):**
- I campi `prezzo` e `valore` nella tabella sono ora formattati con due decimali (es. 6543.02 invece di 6543.0213)
- La formattazione viene applicata sia in `refresh_products()` che in `on_search()`
- Gli altri campi (id, nome, codice, quantità, ecc.) rimangono invariati

**Form web sincronizzato con campi configurati (dicembre 2026):**
- Aggiunto endpoint `GET /api/fields` in `web_server.py` che restituisce i campi visibili escludendo `id` e `valore`, mantenendo `nome`, `quantità`, `prezzo` come obbligatori
- Modificato `web_page.html` per rimuovere i campi fissi e lasciare `<div id="dynamic-fields"></div>`
- Aggiornato `web_page.js`:
  - Aggiunta funzione `loadFormFields()` per caricare e generare dinamicamente i campi in base alle risposte da `/api/fields`
  - Modificato l'evento `DOMContentLoaded` per caricare sia i campi che i prodotti
  - Aggiornato il gestore `submit` del form per inviare tutti i campi come JSON
- Aggiornato `web_server.py`:
  - Modificato il handler `POST /api/add_product` per ricevere JSON e salvare tutti i campi ricevuti (oltre a `nome`, `quantità`, `prezzo`, gli altri sono trattati come `**extra_data`)
- Input `quantità` e `prezzo` sono di tipo `number`; `descrizione` usa `<textarea>`; gli altri sono `text`
- Il POST invia i dati come JSON, non più come `x-www-form-urlencoded`
- I campi aggiuntivi (es. `codice`) vengono salvati insieme ai dati obbligatori

## Prossimi passi
- Test completo delle funzionalità su dispositivo reale
- Eventuali ottimizzazioni UX/UI
