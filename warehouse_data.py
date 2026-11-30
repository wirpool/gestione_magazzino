#!/usr/bin/env python3
"""Gestione dei dati del magazzino con persistenza su file JSON."""

import json
import os
import threading
from typing import Dict, List, Optional


class Warehouse:
    """Gestisce il magazzino dei prodotti."""

    def __init__(self, data_file: str = "warehouse_data.json"):
        self.data_file = data_file
        self.products: Dict[int, Dict] = {}
        self.next_id = 1
        self._version = 0
        self._lock = threading.Lock()
        self._load_data()

    def _load_data(self):
        """Carica i dati dal file JSON se esiste."""
        with self._lock:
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

    def _increment_version(self):
        """Incrementa il contatore di versione."""
        self._version += 1

    def get_version(self) -> int:
        """Restituisce il contatore di versione corrente."""
        with self._lock:
            return self._version

    def add_product(self, name: str, quantity: int, price: float) -> int:
        """Aggiunge un prodotto al magazzino e restituisce l'ID."""
        with self._lock:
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
            self._increment_version()
            return product_id

    def get_product(self, product_id: int) -> Optional[Dict]:
        """Restituisce un prodotto per ID."""
        with self._lock:
            product = self.products.get(product_id)
            if product is None:
                return None
            result = product.copy()
            result['id'] = product_id
            return result

    def update_product(self, product_id: int, name: str = None,
                       quantity: int = None, price: float = None) -> bool:
        """Modifica un prodotto esistente."""
        with self._lock:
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
            self._increment_version()
            return True

    def delete_product(self, product_id: int) -> bool:
        """Elimina un prodotto dal magazzino."""
        with self._lock:
            if product_id not in self.products:
                return False

            del self.products[product_id]
            self._save_data()
            self._increment_version()
            return True

    def list_products(self) -> List[Dict]:
        """Restituisce tutti i prodotti come lista di dizionari."""
        with self._lock:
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
        with self._lock:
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
        with self._lock:
            total = 0.0
            for product in self.products.values():
                total += product['quantity'] * product['price']
            return total
