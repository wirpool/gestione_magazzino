#!/usr/bin/env python3
"""Finestra di dialogo per aggiungere un prodotto."""

import tkinter as tk
from tkinter import ttk, messagebox


class AddProductDialog:
    """Finestra di dialogo per aggiungere un prodotto."""
    
    def __init__(self, parent):
        self.parent = parent
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Aggiungi Prodotto")
        self.dialog.geometry("350x220")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        self.dialog.resizable(False, False)
        self.dialog.update_idletasks()
        screen_width = self.dialog.winfo_screenwidth()
        screen_height = self.dialog.winfo_screenheight()
        window_width = 350
        window_height = 220
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.dialog.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        self._create_widgets()
        self.dialog.wait_window(self.dialog)
    
    def _create_widgets(self):
        """Crea i widget della dialog."""
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="Nome prodotto:", font=('Helvetica', 10)).grid(
            row=0, column=0, sticky=tk.W, pady=5)
        self.name_var = tk.StringVar()
        self.name_entry = ttk.Entry(main_frame, textvariable=self.name_var, width=30)
        self.name_entry.grid(row=0, column=1, pady=5, padx=5)
        self.name_entry.focus()
        
        ttk.Label(main_frame, text="Quantità:", font=('Helvetica', 10)).grid(
            row=1, column=0, sticky=tk.W, pady=5)
        self.quantity_var = tk.StringVar()
        self.quantity_entry = ttk.Entry(main_frame, textvariable=self.quantity_var, width=30)
        self.quantity_entry.grid(row=1, column=1, pady=5, padx=5)
        
        ttk.Label(main_frame, text="Prezzo (€):", font=('Helvetica', 10)).grid(
            row=2, column=0, sticky=tk.W, pady=5)
        self.price_var = tk.StringVar()
        self.price_entry = ttk.Entry(main_frame, textvariable=self.price_var, width=30)
        self.price_entry.grid(row=2, column=1, pady=5, padx=5)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Aggiungi", 
                  command=self.on_add).grid(row=0, column=0, padx=10)
        ttk.Button(button_frame, text="Annulla", 
                  command=self.dialog.destroy).grid(row=0, column=1, padx=10)
    
    def on_add(self):
        """Conferma l'aggiunta del prodotto."""
        name = self.name_var.get().strip()
        if not name:
            messagebox.showwarning("Errore", "Il nome del prodotto è obbligatorio.")
            return
        
        try:
            quantity = int(self.quantity_var.get())
            price = float(self.price_var.get())
            
            if quantity < 0 or price < 0:
                messagebox.showwarning("Errore", "Quantità e prezzo devono essere positivi.")
                return
            
            self.result = (name, quantity, price)
            self.dialog.destroy()
        except ValueError:
            messagebox.showwarning("Errore", "Quantità e prezzo devono essere numeri validi.")
