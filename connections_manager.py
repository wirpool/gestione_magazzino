#!/usr/bin/env python3
"""Gestore delle connessioni dei dispositivi."""

import json
import os
from datetime import datetime


class ConnectionsManager:
    """Gestisce le connessioni dei dispositivi."""

    def __init__(self, connections_file='device_connections.json'):
        self.connections_file = connections_file
        self.connections = []
        self._load_connections()

    def _load_connections(self):
        """Carica le connessioni dal file JSON."""
        if os.path.exists(self.connections_file):
            try:
                with open(self.connections_file, 'r') as f:
                    data = json.load(f)
                    self.connections = data.get('connections', [])
            except (json.JSONDecodeError, IOError):
                self.connections = []
        else:
            self.connections = []

    def _save_connections(self):
        """Salva le connessioni sul file JSON."""
        try:
            with open(self.connections_file, 'w') as f:
                json.dump({'connections': self.connections}, f, indent=2)
        except IOError as e:
            print(f"Errore nel salvataggio connessioni: {e}")

    def add_connection(self, device_name, device_type='mobile', ip_address=None):
        """Aggiunge una nuova connessione."""
        connection = {
            'id': len(self.connections) + 1,
            'device_name': device_name,
            'device_type': device_type,
            'ip_address': ip_address,
            'connected_at': datetime.now().isoformat(),
            'last_activity': datetime.now().isoformat()
        }
        self.connections.append(connection)
        self._save_connections()
        return connection

    def remove_connection(self, connection_id):
        """Rimuove una connessione."""
        for i, conn in enumerate(self.connections):
            if conn['id'] == connection_id:
                del self.connections[i]
                self._save_connections()
                return True
        return False

    def update_activity(self, connection_id):
        """Aggiorna l'ultima attività di una connessione."""
        for conn in self.connections:
            if conn['id'] == connection_id:
                conn['last_activity'] = datetime.now().isoformat()
                self._save_connections()
                return True
        return False

    def get_connections(self):
        """Restituisce tutte le connessioni."""
        return self.connections

    def get_connection_count(self):
        """Restituisce il numero di connessioni attive."""
        return len(self.connections)

    def clear_connections(self):
        """Rimuove tutte le connessioni."""
        self.connections = []
        self._save_connections()