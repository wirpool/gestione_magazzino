#!/usr/bin/env python3
"""Server HTTP per la gestione del magazzino via web."""

import http.server
import json
import os
import socketserver
import threading
import socket
import secrets
import re
from urllib.parse import parse_qs, urlparse


# Directory del progetto per percorsi assoluti
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))


# Codice segreto generato all'avvio del server
SERVER_SECRET = secrets.token_urlsafe(16)


class WebHandler(http.server.BaseHTTPRequestHandler):
    """Handler per le richieste HTTP."""

    # Attributi di classe per condividere gli oggetti
    warehouse = None
    connections_manager = None
    secret = SERVER_SECRET

    def log_message(self, format, *args):
        """Log semplificato delle richieste."""
        print(f"[WebServer] {args[0]}")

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
        if self.connections_manager:
            client_ip = self.client_address[0]
            # Cerca se l'IP è già registrato
            existing_connection = None
            for conn in self.connections_manager.get_connections():
                if conn.get('ip_address') == client_ip:
                    existing_connection = conn
                    break
            
            if existing_connection:
                # Aggiorna l'ultima attività
                self.connections_manager.update_activity(existing_connection['id'])
                print(f"[WebServer] Dispositivo aggiornato: {client_ip}")
            else:
                # Aggiungi nuova connessione (uso 'web' come device_type per il browser)
                self.connections_manager.add_connection('Web Browser', 'web', client_ip)
                print(f"[WebServer] Nuovo dispositivo registrato: {client_ip}")

    def send_json_response(self, data, status=200):
        """Invia una risposta JSON."""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    def send_file_response(self, filepath, content_type):
        """Invia un file con il content type specificato."""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
            self.end_headers()
            self.wfile.write(content.encode('utf-8'))
        except FileNotFoundError:
            self.send_response(404)
            self.end_headers()
        except Exception as e:
            print(f"[WebServer] Errore nel caricamento file: {e}")
            self.send_response(500)
            self.end_headers()

    def do_GET(self):
        """Gestisce le richieste GET."""
        self.register_device()
        parsed_path = urlparse(self.path)
        path = parsed_path.path

        # Controllo IP: rifiuta richieste da IP non locali (tranne per l'index che serve per il QR)
        if not self.check_ip_allowed():
            self.send_forbidden("Accesso consentito solo dalla rete locale")
            return

        # Controllo secret code per le API (ma non per l'index e i file statici)
        if path.startswith('/api/') and not self.check_secret():
            self.send_forbidden("Codice segreto mancante o non valido")
            return

        if path == '/' or path == '/index.html':
            filepath = os.path.join(PROJECT_DIR, 'web_page.html')
            self.send_file_response(filepath, 'text/html; charset=utf-8')
        
        elif path == '/web_page.css':
            filepath = os.path.join(PROJECT_DIR, 'web_page.css')
            self.send_file_response(filepath, 'text/css; charset=utf-8')
        
        elif path == '/web_page.js':
            filepath = os.path.join(PROJECT_DIR, 'web_page.js')
            self.send_file_response(filepath, 'application/javascript; charset=utf-8')
        
        elif path == '/api/products':
            products = self.warehouse.list_products() if self.warehouse else []
            self.send_json_response(products)
        
        elif path == '/api/fields':
            # Restituisce i campi visibili escludendo id e valore
            visible_fields = self.warehouse.get_visible_fields() if self.warehouse else []
            # Escludi id e valore, mantieni gli altri campi
            fields = [f for f in visible_fields if f not in ['id', 'valore']]
            # Assicura che i campi obbligatori siano presenti
            required = ['nome', 'quantità', 'prezzo']
            for req in required:
                if req not in fields:
                    fields.append(req)
            self.send_json_response({'fields': fields})
        
        elif path.startswith('/api/products?'):
            query = parse_qs(parsed_path.query)
            term = query.get('q', [''])[0]
            products = self.warehouse.search_products(term) if self.warehouse else []
            self.send_json_response(products)
        
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        """Gestisce le richieste POST."""
        self.register_device()
        content_length = int(self.headers.get('Content-Length', 0))
        
        # Controllo IP
        if not self.check_ip_allowed():
            self.send_forbidden("Accesso consentito solo dalla rete locale")
            return

        # Controllo secret code per le API
        if not self.check_secret():
            self.send_forbidden("Codice segreto mancante o non valido")
            return
        
        if content_length > 0:
            post_data = self.rfile.read(content_length).decode('utf-8')
            
            if self.path == '/api/add_product':
                # Parsing dei dati JSON
                try:
                    data = json.loads(post_data)
                except json.JSONDecodeError:
                    self.send_json_response({'error': 'Dati JSON non validi'}, 400)
                    return
                
                name = data.get('name', '').strip()
                
                try:
                    quantity = int(data.get('quantity', 0))
                    price = float(data.get('price', 0))
                except (ValueError, TypeError):
                    self.send_json_response({'error': 'Dati non validi'}, 400)
                    return
                
                if not name:
                    self.send_json_response({'error': 'Il nome è obbligatorio'}, 400)
                    return
                
                # Prepara i dati aggiuntivi da salvare
                extra_data = {}
                
                # Tutti gli altri campi ricevuti vengono salvati come dati aggiuntivi
                for key, value in data.items():
                    if key not in ['name', 'quantity', 'price', 'description']:
                        # Converti i valori in stringa
                        extra_data[key] = str(value) if value else ''
                
                warehouse = None
                if self.warehouse:
                    product_id = self.warehouse.add_product(name, quantity, price, **extra_data)
                    warehouse = self.warehouse
                else:
                    self.send_json_response({'error': 'Server non configurato'}, 500)
                    return
                
                if product_id > 0:
                    self.send_json_response({
                        'success': True,
                        'message': 'Prodotto aggiunto con successo',
                        'id': product_id
                    })
                else:
                    self.send_json_response({'error': 'Dati non validi'}, 400)
            else:
                self.send_response(404)
                self.end_headers()
        else:
            self.send_response(400)
            self.end_headers()


class ThreadedHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    """Server HTTP multi-thread."""
    daemon_threads = True
    allow_reuse_address = True


class WebServer:
    """Gestore del server HTTP."""

    def __init__(self, host='0.0.0.0', port=8080, warehouse=None, connections_manager=None):
        self.host = host
        self.port = port
        self.server = None
        self.thread = None
        self.is_running = False
        WebHandler.warehouse = warehouse
        WebHandler.connections_manager = connections_manager

    def start(self):
        """Avvia il server in un thread separato."""
        # Configura il server con riutilizzo dell'indirizzo per evitare problemi di binding
        self.server = ThreadedHTTPServer((self.host, self.port), WebHandler)
        self.thread = threading.Thread(target=self._run_server)
        self.thread.daemon = True
        self.is_running = True
        self.thread.start()
        # Mostra l'IP locale effettivo (non 0.0.0.0) per la connessione
        local_ip = self.get_local_ip()
        display_ip = local_ip if local_ip and local_ip != '127.0.0.1' else self.host
        print(f"[WebServer] Server avviato su http://{display_ip}:{self.port}")
        print(f"[WebServer] Codice segreto: {WebHandler.secret}")

    def _run_server(self):
        """Loop principale del server."""
        try:
            self.server.serve_forever()
        except Exception as e:
            print(f"[WebServer] Errore nel server: {e}")

    def stop(self):
        """Ferma il server."""
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.is_running = False
            print("[WebServer] Server fermato")

    def get_url(self):
        """Restituisce l'URL del server senza secret code (per uso interno)."""
        return f"http://{self.host}:{self.port}"

    def get_url_with_secret(self):
        """Restituisce l'URL completo con il codice segreto per il QR code."""
        return f"http://{self.host}:{self.port}?k={WebHandler.secret}"

    def get_local_ip(self):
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


if __name__ == '__main__':
    """Avvia il server web direttamente per test."""
    server = WebServer(host='0.0.0.0', port=8080)
    server.start()
    print(f"[WebServer] Server attivo su http://localhost:8080")
    print(f"[WebServer] IP locale: {server.get_local_ip()}")
    print("[WebServer] Premi Ctrl+C per fermare")
    try:
        while server.is_running:
            import time
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[WebServer] Arresto in corso...")
        server.stop()