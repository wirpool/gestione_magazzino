#!/usr/bin/env python3
"""
Programma per la gestione di un magazzino con interfaccia grafica.
Funzionalità: inserimento, ricerca, modifica, eliminazione e visualizzazione prodotti.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from typing import Dict, List, Optional


class Warehouse:
    """Gestisce il magazzino dei prodotti."""
    
    def __init__(self, data_file: str = "warehouse_data.json"):
        self.data_file = data_file
        self.products: Dict[int, Dict] = {}
        self.next_id = 1
        self._load_data()
    
    def _load_data(self):
        """Carica i dati dal file JSON se esiste."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.products = {int(k): v for k, v in data.get('products', {}).items()}
                    self.next_id = data.get('next_id', 1)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Errore nel caricamento: {e}")
                self.products = {}
                self.next_id = 1
        else:
            print("Nuovo magazzino creato.")
    
    def _save_data(self):
        """Salva i dati sul file JSON."""
        try:
            data = {
                'products': self.products,
                'next_id': self.next_id
            }
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2)
        except IOError as e:
            print(f"Errore nel salvataggio: {e}")
    
    def add_product(self, name: str, quantity: int, price: float) -> int:
        """Aggiunge un prodotto al magazzino e restituisce l'ID."""
        if quantity < 0 or price < 0:
            return -1
        
        product_id = self.next_id
        self.products[product_id] = {
            'name': name,
            'quantity': quantity,
            'price': price
        }
        self.next_id += 1
        self._save_data()
        return product_id
    
    def get_product(self, product_id: int) -> Optional[Dict]:
        """Restituisce un prodotto per ID."""
        return self.products.get(product_id)
    
    def update_product(self, product_id: int, name: str = None, 
                       quantity: int = None, price: float = None) -> bool:
        """Modifica un prodotto esistente."""
        if product_id not in self.products:
            return False
        
        product = self.products[product_id]
        
        if name is not None:
            product['name'] = name
        if quantity is not None:
            if quantity < 0:
                return False
            product['quantity'] = quantity
        if price is not None:
            if price < 0:
                return False
            product['price'] = price
        
        self._save_data()
        return True
    
    def delete_product(self, product_id: int) -> bool:
        """Elimina un prodotto dal magazzino."""
        if product_id not in self.products:
            return False
        
        del self.products[product_id]
        self._save_data()
        return True
    
    def list_products(self) -> List[Dict]:
        """Restituisce tutti i prodotti come lista di dizionari."""
        products_list = []
        for pid, product in self.products.items():
            value = product['quantity'] * product['price']
            product_with_id = product.copy()
            product_with_id['id'] = pid
            product_with_id['value'] = value
            products_list.append(product_with_id)
        return products_list
    
    def search_products(self, term: str) -> List[Dict]:
        """Cerca prodotti per nome."""
        term = term.lower()
        results = []
        for pid, product in self.products.items():
            if term in product['name'].lower():
                value = product['quantity'] * product['price']
                product_with_id = product.copy()
                product_with_id['id'] = pid
                product_with_id['value'] = value
                results.append(product_with_id)
        return results
    
    def get_total_value(self) -> float:
        """Calcola il valore totale del magazzino."""
        total = 0.0
        for product in self.products.values():
            total += product['quantity'] * product['price']
        return total


class WarehouseApp:
    """Interfaccia grafica per la gestione del magazzino."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Gestione Magazzino")
        self.root.geometry("900x600")
        
        style = ttk.Style()
        style.theme_use('clam')
        
        self.warehouse = Warehouse()
        self.selected_product_id = None
        
        self._create_widgets()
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


class EditProductDialog:
    """Finestra di dialogo per modificare un prodotto."""
    
    def __init__(self, parent, product):
        self.parent = parent
        self.product = product
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Modifica Prodotto")
        self.dialog.geometry("350x250")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        self.dialog.resizable(False, False)
        
        self._create_widgets()
        self.dialog.wait_window(self.dialog)
    
    def _create_widgets(self):
        """Crea i widget della dialog."""
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text=f"ID Prodotto: {self.product['id']}", 
                 font=('Helvetica', 10, 'bold')).grid(
            row=0, column=0, columnspan=2, pady=10, sticky=tk.W)
        
        ttk.Label(main_frame, text="Nome:", font=('Helvetica', 10)).grid(
            row=1, column=0, sticky=tk.W, pady=5)
        self.name_var = tk.StringVar(value=self.product['name'])
        self.name_entry = ttk.Entry(main_frame, textvariable=self.name_var, width=30)
        self.name_entry.grid(row=1, column=1, pady=5, padx=5)
        
        ttk.Label(main_frame, text="Quantità:", font=('Helvetica', 10)).grid(
            row=2, column=0, sticky=tk.W, pady=5)
        self.quantity_var = tk.StringVar(value=str(self.product['quantity']))
        self.quantity_entry = ttk.Entry(main_frame, textvariable=self.quantity_var, width=30)
        self.quantity_entry.grid(row=2, column=1, pady=5, padx=5)
        
        ttk.Label(main_frame, text="Prezzo (€):", font=('Helvetica', 10)).grid(
            row=3, column=0, sticky=tk.W, pady=5)
        self.price_var = tk.StringVar(value=str(self.product['price']))
        self.price_entry = ttk.Entry(main_frame, textvariable=self.price_var, width=30)
        self.price_entry.grid(row=3, column=1, pady=5, padx=5)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Salva", 
                  command=self.on_save).grid(row=0, column=0, padx=10)
        ttk.Button(button_frame, text="Annulla", 
                  command=self.dialog.destroy).grid(row=0, column=1, padx=10)
    
    def on_save(self):
        """Conferma la modifica del prodotto."""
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


def main():
    """Funzione principale dell'applicazione."""
    root = tk.Tk()
    app = WarehouseApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
