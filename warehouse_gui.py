#!/usr/bin/env python3
"""Interfaccia grafica principale per la gestione del magazzino."""

import tkinter as tk
from tkinter import ttk, messagebox

from warehouse_data import Warehouse
from add_product_dialog import AddProductDialog
from edit_product_dialog import EditProductDialog
from phone_menu import PhoneMenu
from data_choice_dialog import DataChoiceDialog
from product_table import ProductTable
from menu_manager import MenuManager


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
        self.menu_manager = MenuManager(self.root, self)
        
        # Campi sempre visibili (minimi)
        self.base_fields = ['id', 'nome', 'codice', 'quantità']
        # Campi aggiuntivi (da selezionare dall'utente)
        self.additional_fields = ['prezzo', 'valore']
        
        self._create_widgets()
        self.refresh_products()
        self._start_version_check()
    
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
        
        # Campi sempre visibili (minimi)
        self.base_fields = ['id', 'nome', 'codice', 'quantità']
        # Campi aggiuntivi (da selezionare dall'utente)
        self.additional_fields = ['prezzo', 'valore']
        initial_columns = self.base_fields + self.additional_fields
        
        # Creazione tabella usando ProductTable
        self.product_table = ProductTable(main_frame, initial_columns)
        
        # Binding eventi tabella
        self.product_table.bind_select(self.on_select)
        self.product_table.bind_double_click(self.on_double_click)
        
        self.status_label = ttk.Label(main_frame, text="Pronto", relief=tk.SUNKEN)
        self.status_label.grid(row=4, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=5)
    
    def refresh_products(self):
        """Ricarica la tabella con tutti i prodotti."""
        self.search_var.set('')
        self.product_table.clear()
        
        # Aggiorna le colonne in base ai campi selezionati
        new_columns = self.warehouse.get_visible_fields()
        
        # Configura le nuove colonne
        self.product_table.setup_columns(new_columns)
        
        products = self.warehouse.list_products()
        
        for i, product in enumerate(products):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.product_table.insert_product_with_tag(product, new_columns, tag)
        
        self.update_stats()
        self.selected_product_id = None
    
    def on_search(self, event):
        """Cerca prodotti mentre si digita."""
        term = self.search_var.get().strip()
        
        if not term:
            self.refresh_products()
            return
        
        self.product_table.clear()
        
        products = self.warehouse.search_products(term)
        
        for i, product in enumerate(products):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.product_table.insert_product_with_tag(product, self.product_table.current_columns, tag)
        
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
        selected_id = self.product_table.get_selected_id()
        if selected_id is not None:
            self.selected_product_id = selected_id
    
    def on_double_click(self, event):
        """Apre la finestra di modifica con doppio click sulla riga."""
        selected_id = self.product_table.get_selected_id()
        if selected_id is None:
            return
        
        product = self.warehouse.get_product(selected_id)
        if not product:
            return
        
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
            
            if self.warehouse.update_product(selected_id, name, quantity, price, **extra_fields):
                self.refresh_products()
                self.status_label.config(text=f"Prodotto {selected_id} aggiornato")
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
                    self.product_table.select_by_id(selected_id)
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
