#!/usr/bin/env python3
"""Modulo di sicurezza per il server web: controlli IP, codice segreto e dispositivi."""

import json
import secrets
import socket
from urllib.parse import parse_qs, urlparse


# Codice segreto generato all'avvio del server
SERVER_SECRET = secrets.token_urlsafe(16)


class SecurityMixin:
    """Mixin con metodi per la sicurezza del server web."""

    def check_ip_allowed(self):
        """Verifica se l'IP del client è in rete locale. Ritorna True se autorizzato."""
        client_ip = self.client_address[0]
        
        # IP locale (loopback) sempre permesso
        if client_ip == '127.0.0.1':
            return True
        
        # Pattern per reti locali: 192.168.x.x, 10.x.x.x, 172.16-31.x.x
        # 192.168.x.x
        if client_ip.startswith('192.168.'):
            return True
        # 10.x.x.x
        if client_ip.startswith('10.'):
            return True
        # 172.16-31.x.x (172.16.0.0 - 172.31.255.255)
        if client_ip.startswith('172.'):
            parts = client_ip.split('.')
            if len(parts) >= 2:
                try:
                    second_octet = int(parts[1])
                    if 16 <= second_octet <= 31:
                        return True
                except ValueError:
                    pass
        
        # IP non autorizzato
        return False

    def check_secret(self):
        """Verifica se la richiesta ha il codice segreto corretto."""
        parsed_path = urlparse(self.path)
        query = parse_qs(parsed_path.query)
        received_secret = query.get('k', [''])[0]
        return received_secret == self.secret

    def send_forbidden(self, message="Accesso non autorizzato"):
        """Invia risposta 403 Forbidden."""
        self.send_response(403)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({'error': message}).encode('utf-8'))

    def register_device(self):
        """Registra o aggiorna il dispositivo client."""
        cm = self.connections_manager if hasattr(self, 'connections_manager') else None
        if cm is None and hasattr(self.__class__, 'connections_manager'):
            cm = self.__class__.connections_manager
        
        if cm:
            client_ip = self.client_address[0]
            # Cerca se l'IP è già registrato
            existing_connection = None
            for conn in cm.get_connections():
                if conn.get('ip_address') == client_ip:
                    existing_connection = conn
                    break
            
            if existing_connection:
                # Aggiorna l'ultima attività
                cm.update_activity(existing_connection['id'])
                print(f"[WebServer] Dispositivo aggiornato: {client_ip}")
            else:
                # Aggiungi nuova connessione (uso 'web' come device_type per il browser)
                cm.add_connection('Web Browser', 'web', client_ip)
                print(f"[WebServer] Nuovo dispositivo registrato: {client_ip}")


def get_server_secret():
    """Restituisce il codice segreto del server."""
    return SERVER_SECRET


def get_local_ip():
    """Tenta di ottenere l'IP locale del computer."""
    try:
        # Crea un socket temporaneo per ottenere l'IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(1)
        # Connette a un IP esterno (non necessario che risponda)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return None
