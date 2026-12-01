#!/usr/bin/env python3
"""Gestione della tabella dei prodotti nell'interfaccia grafica."""

import tkinter as tk
from tkinter import ttk


class ProductTable:
    """Classe per la gestione della tabella dei prodotti."""
    
    # Etichette per le colonne
    COLUMN_LABELS = {
        'id': 'ID',
        'nome': 'Nome',
        'codice': 'Codice',
        'quantità': 'Quantità',
        'prezzo': 'Prezzo (€)',
        'valore': 'Valore (€)',
        'descrizione': 'Descrizione',
        'marca': 'Marca',
        'modello': 'Modello',
        'peso': 'Peso',
        'volume': 'Volume',
        'categoria': 'Categoria',
        'scaffale': 'Scaffale',
        'primo_scarico': 'Primo Scarico'
    }
    
    # Larghezze di default per le colonne
    COLUMN_WIDTHS = {
        'id': 50,
        'nome': 200,
        'codice': 100,
        'quantità': 80,
        'prezzo': 100,
        'valore': 100,
        'descrizione': 150,
        'marca': 100,
        'modello': 100,
        'peso': 80,
        'volume': 80,
        'categoria': 100,
        'scaffale': 80,
        'primo_scarico': 100
    }
    
    def __init__(self, parent_frame, columns):
        """
        Inizializza la tabella.
        
        Args:
            parent_frame: Frame genitore per la tabella
            columns: Lista di colonne iniziali
        """
        self.parent_frame = parent_frame
        
        # Creazione frame tabella
        table_frame = ttk.Frame(parent_frame)
        table_frame.grid(row=3, column=0, columnspan=4, pady=10, 
                        sticky=(tk.W, tk.E, tk.N, tk.S))
        
        parent_frame.columnconfigure(3, weight=1)
        parent_frame.rowconfigure(3, weight=1)
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Creazione Treeview
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings',
                                yscrollcommand=scrollbar.set)
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        scrollbar.config(command=self.tree.yview)
        
        # Configurazione stile
        self.tree.tag_configure('oddrow', background='#f0f0f0')
        self.tree.tag_configure('evenrow', background='white')
        
        # Variabili di stato
        self.current_columns = list(columns)
        
    def setup_columns(self, columns):
        """
        Configura le colonne della tabella.
        
        Args:
            columns: Lista delle colonne da visualizzare
        """
        self.current_columns = list(columns)
        
        # Rimuovi colonne precedenti
        try:
            self.tree.config(columns=())
        except tk.TclError:
            pass
        
        # Configura nuove colonne
        self.tree.config(columns=self.current_columns)
        
        # Imposta intestazioni e larghezze
        for col in self.current_columns:
            label = self.COLUMN_LABELS.get(col, col.capitalize())
            width = self.COLUMN_WIDTHS.get(col, 100)
            self.tree.heading(col, text=label)
            # Allinea a destra per numeri (prezzo, valore), a sinistra per il resto
            if col in ['prezzo', 'valore']:
                anchor = tk.E
            elif col == 'id':
                anchor = tk.CENTER
            else:
                anchor = tk.W
            self.tree.column(col, width=width, anchor=anchor)
        
        # ID è sempre centrale
        self.tree.column('id', width=50, anchor=tk.CENTER)
        
        # Mostra tutte le colonne
        self.tree['displaycolumns'] = self.current_columns
        
    def insert_product(self, product, columns):
        """
        Inserisce un prodotto nella tabella.
        
        Args:
            product: Dizionario con i dati del prodotto
            columns: Lista delle colonne da visualizzare
            
        Returns:
            ID dell'item inserito
        """
        values = []
        for col in columns:
            val = product.get(col, '')
            # Formatta prezzo e valore con due decimali
            if col in ['prezzo', 'valore'] and isinstance(val, (int, float)):
                val = f"{val:.2f}"
            values.append(val)
        
        return self.tree.insert('', tk.END, values=tuple(values))
    
    def insert_product_with_tag(self, product, columns, tag):
        """
        Inserisce un prodotto nella tabella con un tag per lo stile.
        
        Args:
            product: Dizionario con i dati del prodotto
            columns: Lista delle colonne da visualizzare
            tag: Tag per lo stile (es. 'evenrow', 'oddrow')
            
        Returns:
            ID dell'item inserito
        """
        item_id = self.insert_product(product, columns)
        self.tree.item(item_id, tags=(tag,))
        return item_id
    
    def clear(self):
        """Rimuove tutti gli elementi dalla tabella."""
        self.tree.delete(*self.tree.get_children())
    
    def get_selected_id(self):
        """Ottiene l'ID del prodotto selezionato.
        
        Returns:
            ID del prodotto selezionato o None
        """
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            values = item.get('values', [])
            if values and len(values) > 0:
                return values[0]
        return None
    
    def get_item_values(self, item_id):
        """Ottiene i valori di un item.
        
        Args:
            item_id: ID dell'item
            
        Returns:
            Lista dei valori o lista vuota
        """
        item = self.tree.item(item_id)
        return item.get('values', [])
    
    def select_by_id(self, product_id):
        """Seleziona un item per ID.
        
        Args:
            product_id: ID del prodotto da selezionare
        """
        for item in self.tree.get_children():
            item_values = self.tree.item(item, 'values')
            if item_values and len(item_values) > 0 and str(item_values[0]) == str(product_id):
                self.tree.selection_set(item)
                self.tree.focus(item)
                break
    
    def bind_select(self, callback):
        """Collega una funzione all'evento di selezione."""
        self.tree.bind('<<TreeviewSelect>>', callback)
    
    def bind_double_click(self, callback):
        """Collega una funzione all'evento di doppio click."""
        self.tree.bind('<Double-1>', callback)