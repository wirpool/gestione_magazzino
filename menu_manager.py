#!/usr/bin/env python3
"""Gestione del menu dell'applicazione."""

import tkinter as tk
from tkinter import messagebox


class MenuManager:
    """Classe per la gestione del menu principale."""
    
    def __init__(self, root, app):
        """
        Inizializza il menu.
        
        Args:
            root: Finestra principale
            app: Istanza di WarehouseApp per le callback
        """
        self.root = root
        self.app = app
        self._create_menu()
    
    def _create_menu(self):
        """Crea il menu principale."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Menu File
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Esci", command=self.root.quit)
        
        # Menu Impostazioni
        settings_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Impostazioni", menu=settings_menu)
        settings_menu.add_command(label="Scelta Dati", command=self.app.show_data_choice)
        
        # Menu Connessione Telefono
        phone_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Connessione Telefono", menu=phone_menu)
        phone_menu.add_command(label="Genera QR Code Web", 
                              command=self.app.phone_menu.generate_qr_code)
        phone_menu.add_command(label="Gestisci Dispositivi Connessi", 
                              command=self.app.phone_menu.show_connected_devices)
        phone_menu.add_separator()
        phone_menu.add_command(label="Avvia/Arresta Server Web", 
                              command=self.app.phone_menu.toggle_web_server)
        
        # Menu About (ultimo a destra)
        about_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="About", menu=about_menu)
        about_menu.add_command(label="Informazioni", command=self.show_about)
    
    def show_about(self):
        """Mostra la finestra About con le informazioni di copyright."""
        about_text = (
            "Gestione Magazzino\n\n"
            "© 2026 Wirpool\n\n"
            "Programma per la gestione di un magazzino:\n"
            "inserimento, ricerca, modifica, eliminazione\n"
            "e visualizzazione dei prodotti.\n\n"
            "Licenza: GPL-3.0-or-later"
        )
        messagebox.showinfo("About - Gestione Magazzino", about_text)