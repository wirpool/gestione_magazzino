# Magazzino

## Scopo
Programma Python per la gestione di un magazzino: inserimento, ricerca, modifica, eliminazione e visualizzazione dei prodotti. Include un server web integrato per accedere ai dati da dispositivi mobili.

## Piattaforma e build
- **Python 3** con Tkinter, eseguibile su Linux/Windows
- Comando per l'esecuzione: `python3 main.py`
- Il server web parte automaticamente dal menu "Connessione Telefono"

## Struttura
- main.py: punto di ingresso dell'applicazione
- warehouse_data.py: classe Warehouse per la gestione dei dati (JSON, campi personalizzati)
- warehouse_gui.py: interfaccia grafica principale con tabella, statistiche e menu
- phone_menu.py: menu di connessione telefono (QR, gestione dispositivi, server web)
- web_server.py: server HTTP integrato per la pagina web
- connections_manager.py: gestione delle connessioni dei dispositivi con persistenza JSON
- qr_generator.py: generazione di QR code per la connessione
- add_product_dialog.py: finestra di dialogo per aggiungere prodotti
- edit_product_dialog.py: finestra di dialogo per modificare prodotti
- data_choice_dialog.py: finestra di dialogo per selezionare i campi visibili nella tabella
- web_page.html: pagina web principale (HTML) con form e tabella
- web_page.css: foglio di stile CSS per la pagina web
- web_page.js: script JavaScript per la logica della pagina web
- web_add_product.html: pagina separata per l'inserimento prodotti
- warehouse_data.json: database locale in JSON per la persistenza dei dati
- images/: cartella per le immagini del progetto
- tests/: cartella per i file di test (vuota)
- PROGETTO.md: documentazione del progetto
- README.md: guida rapida all'uso

## Decisioni prese
- Database locale in JSON (warehouse_data.json)
- Interfaccia grafica moderna con Tkinter usando il tema 'clam'
- Campi prodotto personalizzabili tramite menu "Impostazioni > Scelta Dati"
- Server HTTP integrato per accesso web (porta 8080)
- Generazione QR code con IP locale per connessione semplice da smartphone
- Gestione dispositivi connessi con persistenza JSON
- Form web sincronizzato con i campi configurati

## Stato
Programma completo e funzionante con interfaccia grafica. Struttura ristrutturata in file separati per migliore leggibilità. Aggiornato il 1 dicembre 2026 con form web sincronizzato e correzione bug server.

## Prossimi passi
- Test completo delle funzionalità su dispositivo reale
- Eventuali ottimizzazioni UX/UI