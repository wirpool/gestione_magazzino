#!/usr/bin/env python3
"""Finestra di dialogo per selezionare i campi visibili."""

import tkinter as tk
from tkinter import ttk, messagebox


class DataChoiceDialog:
    """Finestra di dialogo per selezionare i campi visibili nella tabella."""
    
    def __init__(self, parent, available_fields, selected_fields):
        self.parent = parent
        self.available_fields = available_fields
        self.selected_fields = list(selected_fields)
        self.result = None
        self.apply_called = False
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Scelta Dati")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        self.dialog.update_idletasks()
        
        window_width = 450
        window_height = 550
        screen_width = self.dialog.winfo_screenwidth()
        screen_height = self.dialog.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.dialog.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        self._create_widgets()
        self.dialog.wait_window(self.dialog)

    def _create_widgets(self):
        """Crea i widget della dialog."""
        main_frame = ttk.Frame(self.dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Titolo
        ttk.Label(main_frame, text="Seleziona i campi da visualizzare:", 
                 font=('Helvetica', 11, 'bold')).pack(pady=10)
        
        ttk.Label(main_frame, text="I campi selezionati verranno visualizzati", 
                 font=('Helvetica', 9)).pack(pady=2)
        ttk.Label(main_frame, text="nella tabella principale.", 
                 font=('Helvetica', 9)).pack(pady=5)
        
        ttk.Label(main_frame, text="ID, nome, codice e quantità sono sempre visibili.", 
                 font=('Helvetica', 8, 'italic')).pack(pady=5)
        
        # Lista dei campi disponibili con checkbutton
        list_frame = ttk.LabelFrame(main_frame, text="Campi disponibili", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.check_vars = {}
        for field in self.available_fields:
            var = tk.BooleanVar(value=field in self.selected_fields)
            self.check_vars[field] = var
            chk = ttk.Checkbutton(list_frame, text=field.capitalize(), variable=var,
                                 onvalue=True, offvalue=False)
            chk.pack(anchor=tk.W, pady=2)
        
        # Pulsanti
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(button_frame, text="Applica", 
                  command=self.on_apply).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Chiudi", 
                  command=self.dialog.destroy).pack(side=tk.RIGHT, padx=5)
    
    def on_apply(self):
        """Applica la selezione dei campi e chiude la finestra."""
        # Determina i campi da mantenere visibili
        # ID, nome, codice e quantità devono SEMPRE essere visibili
        required_fields = ['id', 'nome', 'codice', 'quantità']
        
        new_selection = list(required_fields)
        
        # Aggiungi i campi selezionati (escludendo quelli richiesti)
        for field in self.available_fields:
            if field in required_fields:
                continue
            if field in self.check_vars and self.check_vars[field].get():
                if field not in new_selection:
                    new_selection.append(field)
        
        self.result = new_selection
        self.apply_called = True
        self.dialog.destroy()
    
    def on_close(self):
        """Chiude la finestra senza applicare le modifiche."""
        self.result = None
        self.dialog.destroy()