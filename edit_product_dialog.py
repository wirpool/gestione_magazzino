#!/usr/bin/env python3
"""Finestra di dialogo per modificare un prodotto."""

import tkinter as tk
from tkinter import ttk, messagebox


class EditProductDialog:
    """Finestra di dialogo per modificare un prodotto."""
    
    def __init__(self, parent, product, fields=None):
        self.parent = parent
        self.product = product
        self.fields = fields or ['nome', 'quantità', 'prezzo']
        self.entries = {}
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Modifica Prodotto")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        self.dialog.update_idletasks()
        
        num_fields = len(self.fields)
        base_height = 200
        extra_height = num_fields * 40
        window_height = min(base_height + extra_height, 600)
        window_width = 450
        
        screen_width = self.dialog.winfo_screenwidth()
        screen_height = self.dialog.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.dialog.geometry(f"{window_width}x{window_height}+{x}+{y}")
        self.dialog.resizable(True, True)
        
        self._create_widgets()
        self.dialog.wait_window(self.dialog)

    def _create_widgets(self):
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        main_frame.columnconfigure(1, weight=1)
        
        ttk.Label(main_frame, text=f"ID Prodotto: {self.product['id']}", 
                  font=('Helvetica', 10, 'bold')).grid(
            row=0, column=0, columnspan=2, pady=10, sticky=tk.W)
        
        fields_to_show = [f for f in self.fields if f not in ['id', 'valore']]
        
        row = 1
        for field in fields_to_show:
            field_label = field.capitalize()
            if field == 'nome':
                field_label = 'Nome'
            elif field == 'quantità':
                field_label = 'Quantità'
            elif field == 'prezzo':
                field_label = 'Prezzo (€)'
            elif field == 'codice':
                field_label = 'Codice'
            
            ttk.Label(main_frame, text=f"{field_label}:", font=('Helvetica', 10)).grid(
                row=row, column=0, sticky=tk.W, pady=5)
            
            value = self.product.get(field, '')
            var = tk.StringVar(value=str(value) if value else '')
            entry = ttk.Entry(main_frame, textvariable=var, width=30)
            entry.grid(row=row, column=1, pady=5, padx=5)
            self.entries[field] = var
            row += 1

        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=row, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Salva", command=self.on_save).grid(row=0, column=0, padx=10)
        ttk.Button(button_frame, text="Annulla", command=self.dialog.destroy).grid(row=0, column=1, padx=10)
    
    def on_save(self):
        try:
            if 'quantità' in self.entries:
                quantity = int(self.entries['quantità'].get())
                if quantity < 0:
                    messagebox.showwarning("Errore", "La quantità deve essere positiva.")
                    return
            
            if 'prezzo' in self.entries:
                price = float(self.entries['prezzo'].get().replace(',', '.'))
                if price < 0:
                    messagebox.showwarning("Errore", "Il prezzo deve essere positivo.")
                    return
        except ValueError:
            messagebox.showwarning("Errore", "Quantità e prezzo devono essere numeri validi.")
            return

        data = {}
        for field in self.entries:
            value = self.entries[field].get().strip()
            if field == 'quantità':
                try:
                    data[field] = int(value)
                except ValueError:
                    data[field] = 0
            elif field == 'prezzo':
                try:
                    data[field] = float(value.replace(',', '.'))
                except ValueError:
                    data[field] = 0.0
            else:
                data[field] = value

        if 'nome' in data:
            data['name'] = data.pop('nome')
        
        self.result = data
        self.dialog.destroy()
