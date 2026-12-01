# Magazzino

## Scopo
Programma Python per la gestione di un magazzino: inserimento, ricerca, modifica, eliminazione e visualizzazione dei prodotti. Include un server web integrato per accedere ai dati da dispositivi mobili tramite QR code. I dati vengono salvati in un file JSON per la persistenza tra le sessioni.

## Piattaforma e build
- **Python 3** con Tkinter, eseguibile su Linux/Windows
- Comando per l'esecuzione: `python3 main.py`
- Per il server web: il server parte automaticamente dal menu "Connessione Telefono"

## Struttura
- warehouse_data.py: classe Warehouse per la gestione dei dati (caricamento/salvataggio JSON, campi personalizzati)
- warehouse_gui.py: classe WarehouseApp per l'interfaccia grafica principale
- phone_menu.py: menu di connessione telefono (QR, gestione dispositivi, server web)
- web_server.py: server HTTP integrato per la pagina web
- connections_manager.py: gestione delle connessioni dei dispositivi
- qr_generator.py: generazione di QR code per la connessione
- add_product_dialog.py: finestra di dialogo per aggiungere prodotti (con campi personalizzati)
- edit_product_dialog.py: finestra di dialogo per modificare prodotti (con campi personalizzati)
- data_choice_dialog.py: finestra di dialogo per selezionare i campi visibili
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
- Campi prodotto personalizzabili tramite menu "Impostazioni > Scelta Dati"
- Campi sempre visibili: ID, nome, codice, quantità
- Campi aggiuntivi selezionabili: prezzo, valore, descrizione, marca, modello, peso, volume, categoria, scaffale, primo_scarico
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

## Prossimi passi
- Test completo delle funzionalità su dispositivo reale
- Eventuali ottimizzazioni UX/UI
