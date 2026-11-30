# Magazzino

## Scopo
Programma Python per la gestione di un magazzino: inserimento, ricerca, modifica, eliminazione e visualizzazione dei prodotti. Include un server web integrato per accedere ai dati da dispositivi mobili tramite QR code. I dati vengono salvati in un file JSON per la persistenza tra le sessioni.

## Piattaforma e build
- **Python 3** con Tkinter, eseguibile su Linux/Windows
- Comando per l'esecuzione: `python3 main.py`
- Per il server web: il server parte automaticamente dal menu "Connessione Telefono"

## Struttura
- warehouse_data.py: classe Warehouse per la gestione dei dati (caricamento/salvataggio JSON)
- warehouse_gui.py: classe WarehouseApp per l'interfaccia grafica principale
- phone_menu.py: menu di connessione telefono (QR, gestione dispositivi, server web)
- web_server.py: server HTTP integrato per la pagina web
- connections_manager.py: gestione delle connessioni dei dispositivi
- qr_generator.py: generazione di QR code per la connessione
- add_product_dialog.py: finestra di dialogo per aggiungere prodotti
- edit_product_dialog.py: finestra di dialogo per modificare prodotti
- web_page.html: pagina web principale (HTML) con form e tabella
- web_page.css: foglio di stile CSS per la pagina web
- web_page.js: script JavaScript per la logica della pagina web
- web_add_product.html: pagina separata per l'inserimento prodotti
- main.py: punto di ingresso dell'applicazione
- warehouse_data.json: database locale in JSON per la persistenza dei dati
- PROGETTO.md: documentazione del progetto
- images/: directory per immagini (eventuale)

## Decisioni prese
- Database locale in JSON (warehouse_data.json) - dati persisti tra le sessioni
- Interfaccia grafica moderna con Tkinter
- Campi prodotto: ID (auto-increment), nome, quantità, prezzo, descrizione
- Gestione del valore totale del magazzino
- Server HTTP integrato per accesso web (porta 8080)
- Generazione QR code con IP locale per connessione semplice da smartphone
- QR code mostrato direttamente in una finestra dell'applicazione
- Gestione dispositivi connessi con persistenza JSON
- Repository GitHub privato
- Divisione per responsabilità: dati, GUI, menu telefono, server, gestione connessioni separati
- Pagina web divisa in HTML, CSS e JS separati per mantenere le 300 righe come limite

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
- Aggiunto `allow_reuse_address = True` al server HTTP per evitare problemi di binding della porta
- Aggiunte due nuove funzioni: `_start_server_async()` e `_show_loading_window_and_qr()` per gestire l'avvio asincrono

## Prossimi passi
- Test completo delle funzionalità su dispositivo reale
- Eventuali ottimizzazioni UX/UI
