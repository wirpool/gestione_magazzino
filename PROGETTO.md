# Magazzino

## Scopo
Programma Python per la gestione di un magazzino: inserimento, ricerca, modifica, eliminazione e visualizzazione dei prodotti. I dati vengono salvati in un file JSON per la persistenza tra le sessioni.

## Piattaforma e build
- **Python 3** con Tkinter, eseguibile su Linux/Windows
- Comando per l'esecuzione: `python3 warehouse_gui.py`

## Struttura
- warehouse_gui.py: programma principale con interfaccia grafica Tkinter e classe Warehouse
- warehouse_data.json: database locale in JSON per la persistenza dei dati

## Decisioni prese
- Database locale in JSON (warehouse_data.json) - dati persisti tra le sessioni
- Interfaccia grafica moderna con Tkinter
- Campi prodotto: ID (auto-increment), nome, quantità, prezzo
- Gestione del valore totale del magazzino

## Stato
Programma completo e funzionante con interfaccia grafica.

## Prossimi passi
- Test completo delle funzionalità