# Magazzino

## Scopo
Programma Python per la gestione di un magazzino: inserimento, ricerca, modifica, eliminazione e visualizzazione dei prodotti. Include un server web integrato per accedere ai dati da dispositivi mobili.

## Piattaforma e build
- **Python 3** con Tkinter, eseguibile su Linux/Windows
- Comando per l'esecuzione: `python3 main.py` (Linux) o `py.exe main.py` (Windows)
- Installazione dipendenze: `py.exe -m pip install -r requirements.txt`
- Il server web parte automaticamente dal menu "Connessione Telefono"

## Struttura
- main.py: punto di ingresso dell'applicazione
- warehouse_data.py: classe Warehouse per la gestione dei dati (JSON, campi personalizzati)
- warehouse_gui.py: interfaccia grafica principale con tabella, statistiche e azioni
- product_table.py: classe ProductTable per la gestione della tabella ttk.Treeview
- phone_menu.py: menu di connessione telefono (QR, gestione dispositivi, server web)
- devices_window.py: finestra per la gestione dei dispositivi connessi
- web_server.py: server HTTP integrato per la pagina web
- security.py: mixin per controlli IP, codice segreto e registrazione dispositivi
- connections_manager.py: gestione delle connessioni dei dispositivi con persistenza JSON
- qr_generator.py: generazione di QR code per la connessione
- add_product_dialog.py: finestra di dialogo per aggiungere prodotti
- edit_product_dialog.py: finestra di dialogo per modificare prodotti
- data_choice_dialog.py: finestra di dialogo per selezionare i campi visibili nella tabella
- menu_manager.py: classe MenuManager per la gestione del menu principale
- web_page.html: pagina web principale (HTML) con form e tabella
- web_page.css: foglio di stile CSS per la pagina web
- web_page.js: script JavaScript per la logica della pagina web
- warehouse_data.json: database locale in JSON per la persistenza dei dati
- images/: cartella per le immagini del progetto
- tests/: cartella per i file di test (vuota)
- PROGETTO.md: documentazione del progetto
- README.md: guida rapida all'uso
- requirements.txt: elenco delle librerie esterne dipendenti

## Decisioni prese
- Database locale in JSON (warehouse_data.json)
- Interfaccia grafica moderna con Tkinter usando il tema 'clam'
- Campi prodotto personalizzabili tramite menu "Impostazioni > Scelta Dati"
- Server HTTP integrato per accesso web (porta 8080)
- Generazione QR code con IP locale per connessione semplice da smartphone
- Gestione dispositivi connessi con persistenza JSON
- Form web sincronizzato con i campi configurati

## Stato
Programma completo e funzionante con interfaccia grafica. Struttura ristrutturata in file separati per migliore leggibilità. Aggiornato il 1 dicembre 2026 con form web sincronizzato, correzione bug server, protezione IP (solo rete locale) e protezione con codice segreto casuale per le API. Dopo ulteriore refactoring il 1 dicembre 2026: tabella estratta in `product_table.py` (208 righe), menu estratto in `menu_manager.py`, `warehouse_gui.py` ridotto a 287 righe rispettando il limite di 300 righe per file. Refactoring del 1 dicembre 2026: controlli di sicurezza spostati in `security.py` (107 righe) per rispettare il limite di 300 righe su `web_server.py`. Refactoring del 1 dicembre 2026: finestra dispositivi connessi spostata in `devices_window.py` (94 righe) per rispettare il limite di 300 righe su `phone_menu.py`.

## Prossimi passi
- Test completo delle funzionalità
- Refactoring di web_server.py per rispettare il limite di 300 righe (331 righe attuali)