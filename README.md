# Gestione Magazzino

Programma Python per la gestione di un magazzino con interfaccia grafica e accesso web integrato.

## Scopo

Questo progetto permette di:
- Inserire, cercare, modificare ed eliminare prodotti dal magazzino
- Visualizzare l'elenco dei prodotti con quantità e prezzo
- Accedere ai dati del magazzino da qualsiasi dispositivo tramite browser web
- Generare un QR code per la connessione semplice da smartphone

## Caratteristiche

- **Interfaccia grafica moderna** con Tkinter
- **Server web integrato** sulla porta 8080
- **Generazione QR code** con IP locale per connessione semplice
- **Gestione dispositivi connessi** con persistenza JSON
- **Database locale** in JSON per la persistenza dei dati
- **Accesso web** per visualizzare e gestire il magazzino da qualsiasi dispositivo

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
3. Clicca su "Connessione Telefono" per accedere alle funzionalità web

### Connessione da smartphone

1. Clicca su "Genera QR Code Web" nel menu "Connessione Telefono"
2. Scansiona il QR code con il browser del tuo smartphone
3. Inserisci l'indirizzo IP manualmente se necessario

### Server web

Il server web è disponibile all'indirizzo: `http://[IP-DEL-COMPUTER]:8080`

La pagina web permette di:
- Visualizzare l'elenco dei prodotti
- Aggiungere nuovi prodotti
- Modificare o eliminare prodotti esistenti

## Struttura del progetto

```
gestione_magazzino/
├── main.py                 # Punto di ingresso dell'applicazione
├── warehouse_data.py       # Gestione dati (caricamento/salvataggio JSON)
├── warehouse_gui.py        # Interfaccia grafica principale
├── phone_menu.py           # Menu connessione telefono (QR, server web)
├── web_server.py           # Server HTTP integrato
├── connections_manager.py  # Gestione dispositivi connessi
├── qr_generator.py         # Generazione QR code
├── add_product_dialog.py   # Finestra per aggiungere prodotti
├── edit_product_dialog.py  # Finestra per modificare prodotti
├── web_page.html           # Pagina web principale
├── web_page.css            # Stili CSS
├── web_page.js             # Logica JavaScript
├── web_add_product.html    # Pagina per aggiunta prodotti
├── warehouse_data.json     # Database locale (creato automaticamente)
└── PROGETTO.md             # Documentazione tecnica
```

## Decisioni progettuali

- **Database JSON**: Permette la persistenza dei dati senza database esterni
- **Server HTTP integrato**: Niente configurazione server separato necessaria
- **QR code con IP locale**: Connessione semplice senza configurazioni complesse
- **Divisione per responsabilità**: File separati per ogni funzionalità (migliore manutenibilità)
- **Pagina web separata**: HTML, CSS e JS in file distinti per rispettare il limite di 300 righe

## Stato del progetto

✅ Programma completo e funzionante con interfaccia grafica
✅ Server web integrato e funzionante
✅ Generazione QR code con IP locale
✅ Accesso web da dispositivi mobili
✅ Gestione dispositivi connessi

## Licenza

Questo progetto è rilasciato sotto licenza GPL-3.0-or-later.

## Autore

Sviluppato da Wirpool

## Changelog

### Novembre 2026
- Implementato server web e generazione QR code con finestra di caricamento immediata
- La finestra di caricamento appare PRIMA dell'avvio del server (risolto bug di visualizzazione)
- Server avviato in modo asincrono in thread separato
- Aggiunto `update_idletasks()` per forzare il rendering della finestra di caricamento