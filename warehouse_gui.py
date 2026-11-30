#!/usr/bin/env python3
"""Interfaccia grafica principale per la gestione del magazzino."""

import tkinter as tk
from tkinter import ttk, messagebox

from warehouse_data import Warehouse
from add_product_dialog import AddProductDialog
from edit_product_dialog import EditProductDialog
from phone_menu import PhoneMenu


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
        
        self._create_widgets()
        self._create_menu()
        self.refresh_products()
        self._start_version_check()
    
    def _create_menu(self):
        """Crea il menu principale."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Menu File
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Esci", command=self.root.quit)
        
        # Menu Connessione Telefono
        phone_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Connessione Telefono", menu=phone_menu)
        phone_menu.add_command(label="Genera QR Code Web", command=self.phone_menu.generate_qr_code)
        phone_menu.add_command(label="Gestisci Dispositivi Connessi", command=self.phone_menu.show_connected_devices)
        phone_menu.add_separator()
        phone_menu.add_command(label="Avvia/Arresta Server Web", command=self.phone_menu.toggle_web_server)
    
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
        
        btn_edit = ttk.Button(action_frame, text="Modifica", 
                             command=self.edit_product)
        btn_edit.grid(row=0, column=1, padx=5)
        
        btn_delete = ttk.Button(action_frame, text="Elimina", 
                                command=self.delete_product)
        btn_delete.grid(row=0, column=2, padx=5)
        
        btn_refresh = ttk.Button(action_frame, text="Ricarica", 
                                command=self.refresh_products)
        btn_refresh.grid(row=0, column=3, padx=5)
        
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
        
        columns = ('ID', 'Nome', 'Quantità', 'Prezzo', 'Valore')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings',
                                yscrollcommand=scrollbar.set)
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        scrollbar.config(command=self.tree.yview)
        
        self.tree.heading('ID', text='ID')
        self.tree.heading('Nome', text='Nome')
        self.tree.heading('Quantità', text='Quantità')
        self.tree.heading('Prezzo', text='Prezzo (€)')
        self.tree.heading('Valore', text='Valore (€)')
        
        self.tree.column('ID', width=50, anchor=tk.CENTER)
        self.tree.column('Nome', width=200, anchor=tk.W)
        self.tree.column('Quantità', width=80, anchor=tk.CENTER)
        self.tree.column('Prezzo', width=100, anchor=tk.E)
        self.tree.column('Valore', width=100, anchor=tk.E)
        
        self.tree.tag_configure('oddrow', background='#f0f0f0')
        self.tree.tag_configure('evenrow', background='white')
        
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
        
        self.status_label = ttk.Label(main_frame, text="Pronto", relief=tk.SUNKEN)
        self.status_label.grid(row=4, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=5)
    
    def refresh_products(self):
        """Ricarica la tabella con tutti i prodotti."""
        self.search_var.set('')
        self.tree.delete(*self.tree.get_children())
        
        products = self.warehouse.list_products()
        
        for i, product in enumerate(products):
            tags = ('evenrow',) if i % 2 == 0 else ('oddrow',)
            self.tree.insert('', tk.END, 
                           values=(product['id'], product['name'], 
                                   product['quantity'], 
                                   f"{product['price']:.2f}",
                                   f"{product['value']:.2f}"),
                           tags=tags)
        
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
            self.tree.insert('', tk.END,
                           values=(product['id'], product['name'],
                                   product['quantity'],
                                   f"{product['price']:.2f}",
                                   f"{product['value']:.2f}"),
                           tags=tags)
        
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
    
    def add_product(self):
        """Aggiunge un nuovo prodotto."""
        dialog = AddProductDialog(self.root)
        if dialog.result:
            name, quantity, price = dialog.result
            product_id = self.warehouse.add_product(name, quantity, price)
            if product_id > 0:
                self.refresh_products()
                self.status_label.config(text=f"Prodotto aggiunto: {name} (ID: {product_id})")
            else:
                messagebox.showerror("Errore", "Quantità e prezzo devono essere positivi.")
    
    def edit_product(self):
        """Modifica un prodotto esistente."""
        if self.selected_product_id is None:
            messagebox.showwarning("Attenzione", "Selezionare un prodotto dalla lista.")
            return
        
        product = self.warehouse.get_product(self.selected_product_id)
        if not product:
            messagebox.showerror("Errore", "Prodotto non trovato.")
            return
        
        dialog = EditProductDialog(self.root, product)
        if dialog.result:
            name, quantity, price = dialog.result
            if self.warehouse.update_product(self.selected_product_id, name, quantity, price):
                self.refresh_products()
                self.status_label.config(text=f"Prodotto {self.selected_product_id} aggiornato")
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
                                     f"Eliminare il prodotto '{product['name']}'?")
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
                self.refresh_products()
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
