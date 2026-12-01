#!/usr/bin/env python3
"""Interfaccia grafica principale per la gestione del magazzino."""

import tkinter as tk
from tkinter import ttk, messagebox

from warehouse_data import Warehouse
from add_product_dialog import AddProductDialog
from edit_product_dialog import EditProductDialog
from phone_menu import PhoneMenu
from data_choice_dialog import DataChoiceDialog


class WarehouseApp:
    """Interfaccia grafica per la gestione del magazzino."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Gestione Magazzino")
        self.root.geometry("900x600")
        
        style = ttk.Style()
        style.theme_use('clam')
        
        self.warehouse = Warehouse()
        self.last_version = self.warehouse.get_version()
        self.selected_product_id = None
        self.phone_menu = PhoneMenu(self)
        
        # Campi sempre visibili (minimi)
        self.base_fields = ['id', 'nome', 'codice', 'quantità']
        # Campi aggiuntivi (da selezionare dall'utente)
        self.additional_fields = ['prezzo', 'valore']
        
        self._create_widgets()
        self._create_menu()
        self.refresh_products()
        self._start_version_check()
    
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
        settings_menu.add_command(label="Scelta Dati", command=self.show_data_choice)
        
        # Menu Connessione Telefono
        phone_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Connessione Telefono", menu=phone_menu)
        phone_menu.add_command(label="Genera QR Code Web", command=self.phone_menu.generate_qr_code)
        phone_menu.add_command(label="Gestisci Dispositivi Connessi", command=self.phone_menu.show_connected_devices)
        phone_menu.add_separator()
        phone_menu.add_command(label="Avvia/Arresta Server Web", command=self.phone_menu.toggle_web_server)
        
        # Menu About (ultimo a destra)
        about_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="About", menu=about_menu)
        about_menu.add_command(label="Informazioni", command=self.show_about)
    
    def show_data_choice(self):
        """Apre la finestra per selezionare i campi visibili."""
        all_fields = self.warehouse.get_all_fields()
        visible_fields = self.warehouse.get_visible_fields()
        
        dialog = DataChoiceDialog(self.root, all_fields, visible_fields)
        # Quando l'utente clicca "Applica", la finestra salva e chiude
        # Dopo la chiusura, aggiorna la tabella se ci sono cambiamenti
        if dialog.result:
            self.warehouse.set_visible_fields(dialog.result)
            self.refresh_products()


    
    def _create_widgets(self):
        """Crea tutti i widget dell'interfaccia."""
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        title_label = ttk.Label(main_frame, text="GESTIONE MAGAZZINO", 
                                font=('Helvetica', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=4, pady=10)
        
        action_frame = ttk.LabelFrame(main_frame, text="Azioni", padding="10")
        action_frame.grid(row=1, column=0, columnspan=4, pady=10, sticky=(tk.W, tk.E))
        
        btn_add = ttk.Button(action_frame, text="+ Aggiungi Prodotto", 
                            command=self.add_product)
        btn_add.grid(row=0, column=0, padx=5)
        
        btn_delete = ttk.Button(action_frame, text="Elimina", 
                                command=self.delete_product)
        btn_delete.grid(row=0, column=1, padx=5)
        
        btn_refresh = ttk.Button(action_frame, text="Ricarica", 
                                command=self.refresh_products)
        btn_refresh.grid(row=0, column=2, padx=5)
        
        search_frame = ttk.Frame(action_frame)
        search_frame.grid(row=0, column=4, padx=20, sticky=tk.E)
        
        ttk.Label(search_frame, text="Cerca:").grid(row=0, column=0, padx=5)
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=25)
        self.search_entry.grid(row=0, column=1, padx=5)
        self.search_entry.bind('<KeyRelease>', self.on_search)
        
        btn_search_clear = ttk.Button(search_frame, text="X", width=3,
                                     command=self.clear_search)
        btn_search_clear.grid(row=0, column=2, padx=5)
        
        stats_frame = ttk.LabelFrame(main_frame, text="Statistiche", padding="10")
        stats_frame.grid(row=2, column=0, columnspan=4, pady=10, sticky=(tk.W, tk.E))
        
        self.total_value_label = ttk.Label(stats_frame, text="Valore Totale: 0.00 €",
                                           font=('Helvetica', 12, 'bold'))
        self.total_value_label.grid(row=0, column=0, padx=20)
        
        self.total_products_label = ttk.Label(stats_frame, text="Prodotti Totali: 0")
        self.total_products_label.grid(row=0, column=1, padx=20)
        
        table_frame = ttk.Frame(main_frame)
        table_frame.grid(row=3, column=0, columnspan=4, pady=10, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        main_frame.columnconfigure(3, weight=1)
        main_frame.rowconfigure(3, weight=1)
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
        
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Costruisci le colonne basandosi sui campi selezionati
        # ID, nome, codice, quantità sono sempre visibili
        self.current_columns = self.base_fields + self.additional_fields
        self.tree = ttk.Treeview(table_frame, columns=self.current_columns, show='headings',
                                yscrollcommand=scrollbar.set)
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        scrollbar.config(command=self.tree.yview)
        
        # Imposta intestazioni e larghezze colonne
        column_labels = {
            'id': 'ID',
            'nome': 'Nome',
            'codice': 'Codice',
            'quantità': 'Quantità',
            'prezzo': 'Prezzo (€)',
            'valore': 'Valore (€)'
        }
        column_widths = {
            'id': 50,
            'nome': 200,
            'codice': 100,
            'quantità': 80,
            'prezzo': 100,
            'valore': 100
        }
        
        for col in self.current_columns:
            label = column_labels.get(col, col.capitalize())
            width = column_widths.get(col, 100)
            self.tree.heading(col, text=label)
            self.tree.column(col, width=width, anchor=tk.E if col in ['prezzo', 'valore'] else tk.W)
        
        # ID è sempre centrale
        self.tree.column('id', width=50, anchor=tk.CENTER)
        
        self.tree.tag_configure('oddrow', background='#f0f0f0')
        self.tree.tag_configure('evenrow', background='white')
        
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
        self.tree.bind('<Double-1>', self.on_double_click)
        
        self.status_label = ttk.Label(main_frame, text="Pronto", relief=tk.SUNKEN)
        self.status_label.grid(row=4, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=5)
    
    def refresh_products(self):
        """Ricarica la tabella con tutti i prodotti."""
        self.search_var.set('')
        self.tree.delete(*self.tree.get_children())
        
        # Aggiorna le colonne in base ai campi selezionati
        new_columns = self.warehouse.get_visible_fields()
        
        # Configura le nuove colonne
        self.current_columns = new_columns
        
        # Rimuovi tutte le colonne precedenti
        # In Python 3.14 columns=() lancia un'eccezione, ma funziona comunque
        try:
            self.tree.config(columns=())
        except tk.TclError:
            pass
        
        # Configura le nuove colonne
        self.tree.config(columns=self.current_columns)
        
        # Imposta intestazioni e larghezze per le nuove colonne
        column_labels = {
            'id': 'ID',
            'nome': 'Nome',
            'codice': 'Codice',
            'quantità': 'Quantità',
            'prezzo': 'Prezzo (€)',
            'valore': 'Valore (€)'
        }
        
        # Imposta le larghezze di default
        default_widths = {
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
        
        for col in self.current_columns:
            label = column_labels.get(col, col.capitalize())
            width = default_widths.get(col, 100)
            self.tree.heading(col, text=label)
            self.tree.column(col, width=width, anchor=tk.E if col in ['prezzo', 'valore'] else tk.W)
        
        # Imposta la colonna ID al centro
        self.tree.column('id', width=50, anchor=tk.CENTER)
        
        # Mostra tutte le colonne
        self.tree['displaycolumns'] = self.current_columns
        
        # Aggiorna la tabella
        self.tree.update()
        
        products = self.warehouse.list_products()
        
        for i, product in enumerate(products):
            tags = ('evenrow',) if i % 2 == 0 else ('oddrow',)
            # Formatta prezzo e valore con due decimali, gli altri campi rimangono invariati
            values = []
            for col in self.current_columns:
                val = product.get(col, '')
                if col in ['prezzo', 'valore'] and isinstance(val, (int, float)):
                    val = f"{val:.2f}"
                values.append(val)
            self.tree.insert('', tk.END, values=tuple(values), tags=tags)
        
        # Aggiorna di nuovo dopo aver inserito i dati
        self.tree.update()



        
        self.update_stats()
        self.selected_product_id = None
    
    def on_search(self, event):
        """Cerca prodotti mentre si digita."""
        term = self.search_var.get().strip()
        
        if not term:
            self.refresh_products()
            return
        
        self.tree.delete(*self.tree.get_children())
        
        products = self.warehouse.search_products(term)
        
        for i, product in enumerate(products):
            tags = ('evenrow',) if i % 2 == 0 else ('oddrow',)
            # Formatta prezzo e valore con due decimali, gli altri campi rimangono invariati
            values = []
            for col in self.current_columns:
                val = product.get(col, '')
                if col in ['prezzo', 'valore'] and isinstance(val, (int, float)):
                    val = f"{val:.2f}"
                values.append(val)
            self.tree.insert('', tk.END, values=tuple(values), tags=tags)
        
        self.update_stats()
        self.selected_product_id = None
    
    def clear_search(self):
        """Pulisce la barra di ricerca."""
        self.search_var.set('')
        self.refresh_products()
    
    def update_stats(self):
        """Aggiorna le statistiche."""
        total_value = self.warehouse.get_total_value()
        total_products = len(self.warehouse.products)
        
        self.total_value_label.config(text=f"Valore Totale: {total_value:.2f} €")
        self.total_products_label.config(text=f"Prodotti Totali: {total_products}")
    
    def on_select(self, event):
        """Gestisce la selezione di un prodotto."""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            self.selected_product_id = item['values'][0]
    
    def on_double_click(self, event):
        """Apre la finestra di modifica con doppio click sulla riga."""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            product_id = item['values'][0]
            
            product = self.warehouse.get_product(product_id)
            if product:
                # Ottieni i campi selezionati per la finestra di modifica
                visible_fields = self.warehouse.get_visible_fields()
                # Assicurati che il prodotto abbia tutti i campi necessari
                for field in visible_fields:
                    if field not in product:
                        product[field] = ''
                
                dialog = EditProductDialog(self.root, product, visible_fields)
                if dialog.result:
                    # Estrai i campi aggiornati
                    data = dialog.result
                    name = data.get('name', data.get('nome', ''))
                    # Passa None se il campo non è presente in dialog.result
                    quantity = data.get('quantità') if 'quantità' in data else None
                    price = data.get('prezzo') if 'prezzo' in data else None
                    
                    # Estrai gli altri campi
                    extra_fields = {k: v for k, v in data.items() 
                                   if k not in ['name', 'nome', 'quantità', 'prezzo', 'valore', 'id']}
                    
                    if self.warehouse.update_product(product_id, name, quantity, price, **extra_fields):
                        self.refresh_products()
                        self.status_label.config(text=f"Prodotto {product_id} aggiornato")
                    else:
                        messagebox.showerror("Errore", "Quantità e prezzo devono essere positivi.")
    
    def add_product(self):
        """Aggiunge un nuovo prodotto."""
        # Ottieni i campi selezionati per il dialogo di aggiunta
        visible_fields = self.warehouse.get_visible_fields()
        dialog = AddProductDialog(self.root, visible_fields)
        if dialog.result:
            data = dialog.result
            name = data.get('name', data.get('nome', ''))
            # Usa 0 come valore iniziale solo se il campo non è visibile
            quantity = data.get('quantità', 0) if 'quantità' in visible_fields else 0
            price = data.get('prezzo', 0.0) if 'prezzo' in visible_fields else 0.0
            
            # Estrai gli altri campi
            extra_fields = {k: v for k, v in data.items() 
                           if k not in ['name', 'nome', 'quantità', 'prezzo', 'valore', 'id']}
            
            product_id = self.warehouse.add_product(name, quantity, price, **extra_fields)
            if product_id > 0:
                self.refresh_products()
                self.status_label.config(text=f"Prodotto aggiunto: {name} (ID: {product_id})")
            else:
                messagebox.showerror("Errore", "Quantità e prezzo devono essere positivi.")

    def delete_product(self):
        """Elimina un prodotto."""
        if self.selected_product_id is None:
            messagebox.showwarning("Attenzione", "Selezionare un prodotto dalla lista.")
            return
        
        product = self.warehouse.get_product(self.selected_product_id)
        if not product:
            messagebox.showerror("Errore", "Prodotto non trovato.")
            return
        
        confirm = messagebox.askyesno("Conferma eliminazione",
                                     f"Eliminare il prodotto '{product.get('nome', '')}'?")
        if confirm:
            if self.warehouse.delete_product(self.selected_product_id):
                self.refresh_products()
                self.status_label.config(text=f"Prodotto {self.selected_product_id} eliminato")

    def _start_version_check(self):
        """Avvia il controllo periodico della versione per aggiornare l'interfaccia."""
        def check_and_update():
            current_version = self.warehouse.get_version()
            if current_version != self.last_version:
                self.last_version = current_version
                # Salva la ricerca e la selezione corrente
                search_term = self.search_var.get().strip()
                selected_id = self.selected_product_id
                # Se c'è un termine di ricerca, riesegui la ricerca; altrimenti ricarica tutti
                if search_term:
                    self.on_search(None)
                else:
                    self.refresh_products()
                # Se il prodotto selezionato esiste ancora, riselezionalo
                if selected_id is not None:
                    for item in self.tree.get_children():
                        item_values = self.tree.item(item, 'values')
                        if item_values and len(item_values) > 0 and item_values[0] == selected_id:
                            self.tree.selection_set(item)
                            self.tree.focus(item)
                            self.selected_product_id = selected_id
                            break
                self.status_label.config(text="Dati aggiornati dal server web")
            self.root.after(2000, check_and_update)
        check_and_update()


def main():
    """Funzione principale dell'applicazione."""
    root = tk.Tk()
    app = WarehouseApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
