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
        self.visible_fields = ['id', 'nome', 'codice', 'quantità', 'prezzo', 'valore']
        self.all_fields = ['id', 'nome', 'codice', 'quantità', 'prezzo', 'valore', 
                          'descrizione', 'marca', 'modello', 'peso', 'volume', 
                          'categoria', 'scaffale', 'primo_scarico']
        self._load_data()

    def _load_data(self):
        """Carica i dati dal file JSON se esiste."""
        with self._lock:
            if os.path.exists(self.data_file):
                try:
                    with open(self.data_file, 'r') as f:
                        data = json.load(f)
                        raw_products = data.get('products', {})
                        # Converti i campi dei prodotti da inglese a italiano
                        converted_products = {}
                        for pid, product in raw_products.items():
                            converted_product = {}
                            # Mappatura campi inglesi → italiani
                            field_map = {
                                'name': 'nome',
                                'quantity': 'quantità',
                                'price': 'prezzo',
                                'description': 'descrizione'
                            }
                            # Copia i valori dai campi inglesi a quelli italiani se necessario
                            for old_key, new_key in field_map.items():
                                if old_key in product and new_key not in product:
                                    product[new_key] = product[old_key]
                            # Copia tutti i campi, escludendo quelli inglesi
                            for key, value in product.items():
                                if key not in field_map:
                                    converted_product[key] = value
                            converted_products[int(pid)] = converted_product
                        self.products = converted_products
                        self.next_id = data.get('next_id', 1)
                        self.visible_fields = data.get('visible_fields', self.visible_fields)
                        # Salva il file con i dati convertiti
                        self._save_data()
                except (json.JSONDecodeError, IOError) as e:
                    print(f"Errore nel caricamento: {e}")
                    self.products = {}
                    self.next_id = 1
            else:
                print("Nuovo magazzino creato.")
                self._save_data()

    def _save_data(self):
        """Salva i dati sul file JSON."""
        try:
            data = {
                'products': self.products,
                'next_id': self.next_id,
                'visible_fields': self.visible_fields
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

    def get_visible_fields(self) -> List[str]:
        """Restituisce i campi visibili."""
        with self._lock:
            return list(self.visible_fields)

    def set_visible_fields(self, fields: List[str]):
        """Imposta i campi visibili."""
        with self._lock:
            if fields:
                self.visible_fields = list(fields)
                self._save_data()
                self._increment_version()

    def get_all_fields(self) -> List[str]:
        """Restituisce tutti i campi disponibili."""
        with self._lock:
            return list(self.all_fields)

    def add_product(self, name: str, quantity: int, price: float, **kwargs) -> int:
        """Aggiunge un prodotto al magazzino e restituisce l'ID."""
        with self._lock:
            if quantity < 0 or price < 0:
                return -1

            product_id = self.next_id
            product = {
                'nome': name,
                'quantità': quantity,
                'prezzo': price
            }
            product.update(kwargs)
            self.products[product_id] = product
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
                       quantity: int = None, price: float = None, **kwargs) -> bool:
        """Modifica un prodotto esistente."""
        with self._lock:
            if product_id not in self.products:
                return False

            product = self.products[product_id]

            if name is not None:
                product['nome'] = name
            if quantity is not None:
                if quantity < 0:
                    return False
                product['quantità'] = quantity
            if price is not None:
                if price < 0:
                    return False
                product['prezzo'] = price

            product.update(kwargs)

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
                value = product.get('quantità', 0) * product.get('prezzo', 0)
                product_with_id = product.copy()
                product_with_id['id'] = pid
                product_with_id['valore'] = value
                products_list.append(product_with_id)
            return products_list

    def search_products(self, term: str) -> List[Dict]:
        """Cerca prodotti per nome."""
        with self._lock:
            term = term.lower()
            results = []
            for pid, product in self.products.items():
                if term in product.get('nome', '').lower():
                    value = product.get('quantità', 0) * product.get('prezzo', 0)
                    product_with_id = product.copy()
                    product_with_id['id'] = pid
                    product_with_id['valore'] = value
                    results.append(product_with_id)
            return results

    def get_total_value(self) -> float:
        """Calcola il valore totale del magazzino."""
        with self._lock:
            total = 0.0
            for product in self.products.values():
                total += product.get('quantità', 0) * product.get('prezzo', 0)
            return total
