# Magazzino

## Scopo
Programma Python per la gestione di un magazzino: inserimento, ricerca, modifica, eliminazione e visualizzazione dei prodotti. I dati vengono salvati in un file JSON per la persistenza tra le sessioni.

## Piattaforma e build
- **Python 3** con Tkinter, eseguibile su Linux/Windows
- Comando per l'esecuzione: `python3 main.py`

## Struttura
- warehouse_data.py: classe Warehouse per la gestione dei dati (caricamento/salvataggio JSON)
- warehouse_gui.py: classe WarehouseApp per l'interfaccia grafica principale
- add_product_dialog.py: finestra di dialogo per aggiungere prodotti
- edit_product_dialog.py: finestra di dialogo per modificare prodotti
- main.py: punto di ingresso dell'applicazione
- warehouse_data.json: database locale in JSON per la persistenza dei dati
- PROGETTO.md: documentazione del progetto
- images/: directory per immagini (eventuale)

## Decisioni prese
- Database locale in JSON (warehouse_data.json) - dati persisti tra le sessioni
- Interfaccia grafica moderna con Tkinter
- Campi prodotto: ID (auto-increment), nome, quantità, prezzo
- Gestione del valore totale del magazzino
- Repository GitHub privato
- Divisione per responsabilità: dati, GUI, dialoghi separati

## Stato
Programma completo e funzionante con interfaccia grafica. Struttura ristrutturata in file separati per migliore leggibilità e manutenibilità. Sincronizzato con GitHub (wirpool/gestione_magazzino) e NAS (/mnt/z/gestione_magazzino).

## Prossimi passi
- Test completo delle funzionalità
