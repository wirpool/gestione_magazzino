# Gestione Magazzino

Programma Python per la gestione di un magazzino con interfaccia grafica e accesso web integrato.

## Scopo

Questo progetto permette di:
- Inserire, cercare, modificare ed eliminare prodotti dal magazzino
- Visualizzare l'elenco dei prodotti con quantità e prezzo
- Personalizzare i campi visibili nella tabella (ID, nome, codice, quantità sono sempre visibili)
- Accedere ai dati del magazzino da qualsiasi dispositivo tramite browser web
- Generare un QR code per la connessione semplice da smartphone

## Caratteristiche

- **Interfaccia grafica moderna** con Tkinter (tema 'clam')
- **Server web integrato** sulla porta 8080 (ThreadedHTTPServer)
- **Generazione QR code** con IP locale per connessione semplice
- **Gestione dispositivi connessi** con persistenza JSON
- **Database locale** in JSON per la persistenza dei dati (warehouse_data.json)
- **Accesso web** per visualizzare e gestire il magazzino da qualsiasi dispositivo
- **Campi personalizzabili** selezionabili tramite menu "Impostazioni > Scelta Dati"
- **Valore totale del magazzino** calcolato automaticamente (quantità × prezzo)
- **Modifica con doppio click** sulla riga della tabella
- **Sincronizzazione form web dinamica**: i campi del form della pagina web sono generati dinamicamente in base ai campi visibili configurati

## Requisiti

- Python 3.x
- Tkinter (incluso nella maggior parte delle distribuzioni Python)
- qrcode (`pip install qrcode[pil]`)
- PIL/Pillow (`pip install Pillow`)

## Installazione

1. Clona o scarica questo repository
2. Installa le dipendenze:
   ```bash
   pip install qrcode[pil] Pillow
   ```
3. Avvia l'applicazione:
   ```bash
   python3 main.py
   ```

## Utilizzo

### Interfaccia grafica

1. Avvia l'applicazione con `python3 main.py`
2. Usa il menu principale per aggiungere, cercare o modificare prodotti
3. Usa il tasto di modifica con doppio click sulla riga della tabella
4. Clicca su "Connessione Telefono" per accedere alle funzionalità web
5. Usa "Impostazioni > Scelta Dati" per personalizzare i campi visibili

### Connessione da smartphone

1. Clicca su "Genera QR Code Web" nel menu "Connessione Telefono"
2. Scansiona il QR code con il browser del tuo smartphone
3. Inserisci l'indirizzo IP manualmente se necessario

### Server web

Il server web è disponibile all'indirizzo: `http://[IP-DEL-COMPUTER]:8080`

La pagina web permette di:
- Visualizzare l'elenco dei prodotti
- Aggiungere nuovi prodotti con form dinamico
- Cercare prodotti per nome

#### Form web dinamico

La pagina web genera automaticamente i campi del form in base ai campi visibili configurati in "Impostazioni > Scelta Dati":

- I campi `id` e `valore` sono esclusi (calcolati automaticamente)
- I campi `nome`, `quantità`, `prezzo` sono sempre obbligatori
- Input `quantità` e `prezzo` sono di tipo `number`
- Input `descrizione` usa `<textarea>`
- Gli altri campi usano `text`
- I dati vengono inviati come JSON (non più come `x-www-form-urlencoded`)
- I campi aggiuntivi (es. `codice`, `marca`, `modello`) vengono salvati insieme ai dati obbligatori

## Struttura del progetto

```
gestione_magazzino/
├── main.py                 # Punto di ingresso dell'applicazione
├── warehouse_data.py       # Gestione dati (caricamento/salvataggio JSON)
├── warehouse_gui.py        # Interfaccia grafica principale
├── product_table.py        # Classe ProductTable per la gestione della tabella
├── menu_manager.py         # Classe MenuManager per la gestione del menu
├── phone_menu.py           # Menu connessione telefono (QR, server web)
├── web_server.py           # Server HTTP integrato
├── connections_manager.py  # Gestione dispositivi connessi
├── qr_generator.py         # Generazione QR code
├── add_product_dialog.py   # Finestra per aggiungere prodotti
├── edit_product_dialog.py  # Finestra per modificare prodotti
├── data_choice_dialog.py   # Finestra per selezionare campi visibili
├── web_page.html           # Pagina web principale
├── web_page.css            # Stili CSS
├── web_page.js             # Logica JavaScript
├── warehouse_data.json     # Database locale (creato automaticamente, escluso dal repository)
├── device_connections.json # Connessioni dispositivi (creato automaticamente, escluso dal repository)
└── PROGETTO.md             # Documentazione tecnica
```

## Decisioni progettuali

- **Database JSON**: Permette la persistenza dei dati senza database esterni
- **Server HTTP integrato**: Niente configurazione server separato necessaria
- **QR code con IP locale**: Connessione semplice senza configurazioni complesse
- **Divisione per responsabilità**: File separati per ogni funzionalità (migliore manutenibilità)
- **Pagina web separata**: HTML, CSS e JS in file distinti per rispettare il limite di 300 righe
- **Server ThreadedHTTPServer**: Permette di gestire più richieste contemporaneamente
- **allow_reuse_address = True**: Attributo di classe per evitare problemi di binding al riavvio
- **server_close() dopo shutdown()**: Per chiudere esplicitamente il socket
- **Form web dinamico**: I campi sono generati in base alla configurazione, escludendo `id` e `valore` e mantenendo obbligatori `nome`, `quantità`, `prezzo`
- **POST come JSON**: I dati vengono inviati come JSON invece che come `x-www-form-urlencoded`
- **Campi extra**: Gli altri campi ricevuti vengono salvati come dati aggiuntivi

## Stato del progetto

✅ Programma completo e funzionante con interfaccia grafica
✅ Server web integrato e funzionante
✅ Generazione QR code con IP locale
✅ Accesso web da dispositivi mobili
✅ Gestione dispositivi connessi
✅ Campi personalizzabili
✅ Modifica con doppio click
✅ Form web sincronizzato dinamicamente

## Licenza

Questo progetto è rilasciato sotto licenza GPL-3.0-or-later.

## Autore

Sviluppato da Wirpool


## Changelog

### Dicembre 2026
- Formattazione prezzo e valore con due decimali nella tabella (es. 6543.02 invece di 6543.0213)
- Esclusi campi calcolati (`id` e `valore`) dalla finestra di aggiunta/modifica prodotti
- In "Aggiungi Prodotto": campi `id` e `valore` non vengono più mostrati (calcolati automaticamente)
- In "Modifica Prodotto": rimosso il campo di sola lettura per `id` e il campo per `valore`
- Rimossi i pulsanti di modifica dalla barra azioni
- Aggiunta funzionalità di modifica con doppio click sulla riga dell'articolo
- Aggiunta scheda "About" nel menu principale con informazioni di copyright (© 2026 Wirpool) e licenza (GPL-3.0-or-later)
- Menu "Impostazioni" con voce "Scelta Dati" per personalizzare i campi visibili
- Supporto per campi personalizzati: marca, modello, descrizione, peso, volume, categoria, scaffale, primo_scarico
- Correzione bug server web: `allow_reuse_address` come attributo di classe
- Aggiunto `server_close()` in `stop()` per chiudere esplicitamente il socket
- Testato riavvio server senza errori "Address already in use"
- Aggiornata gestione colonne della tabella con campi personalizzati
- **Sincronizzazione form web**: i campi del form sono generati dinamicamente in base ai campi visibili configurati
- Aggiunto endpoint `GET /api/fields` che restituisce i campi visibili escludendo `id` e `valore`
- Modificato `web_page.html` per usare `<div id="dynamic-fields"></div>` al posto dei campi fissi
- Aggiornato `web_page.js` con `loadFormFields()` e invio JSON al POST
- Aggiornato `web_server.py` per ricevere JSON e salvare campi aggiuntivi

### Novembre 2026
- Implementato server web e generazione QR code con finestra di caricamento immediata
- La finestra di caricamento appare PRIMA dell'avvio del server (risolto bug di visualizzazione)
- Server avviato in modo asincrono in thread separato
- Aggiunto `update_idletasks()` per forzare il rendering della finestra di caricamento
