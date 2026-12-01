#!/usr/bin/env python3
"""Server HTTP per la gestione del magazzino via web."""

import http.server
import json
import os
import socketserver
import threading
from urllib.parse import parse_qs, urlparse

from security import SecurityMixin, get_server_secret, get_local_ip


# Directory del progetto per percorsi assoluti
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))


class WebHandler(SecurityMixin, http.server.BaseHTTPRequestHandler):
    """Handler per le richieste HTTP."""

    # Attributi di classe per condividere gli oggetti
    warehouse = None
    connections_manager = None
    secret = get_server_secret()

    def log_message(self, format, *args):
        """Log semplificato delle richieste."""
        print(f"[WebServer] {args[0]}")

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

        # Register device only for API requests
        if path.startswith('/api/'):
            self.register_device()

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
            query = parse_qs(parsed_path.query)
            term = query.get('q', [''])[0]
            if term:
                products = self.warehouse.search_products(term) if self.warehouse else []
            else:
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
        

        
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        """Gestisce le richieste POST."""
        content_length = int(self.headers.get('Content-Length', 0))
        
        # Controllo IP
        if not self.check_ip_allowed():
            self.send_forbidden("Accesso consentito solo dalla rete locale")
            return

        # Controllo secret code per le API
        if not self.check_secret():
            self.send_forbidden("Codice segreto mancante o non valido")
            return
        
        # Register device
        self.register_device()
        
        if content_length > 0:
            post_data = self.rfile.read(content_length).decode('utf-8')
            
            if urlparse(self.path).path == '/api/add_product':
                # Parsing dei dati JSON
                try:
                    data = json.loads(post_data)
                except json.JSONDecodeError:
                    self.send_json_response({'error': 'Dati JSON non validi'}, 400)
                    return
                
                name = data.get('nome', '').strip()
                
                try:
                    quantity = int(data.get('quantità', 0))
                    price = float(data.get('prezzo', 0))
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
                    if key not in ['nome', 'quantità', 'prezzo']:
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
        return get_local_ip()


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