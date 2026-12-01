#!/usr/bin/env python3
"""Menu di connessione telefono per la gestione del magazzino."""

import tkinter as tk
from tkinter import ttk, messagebox
import socket
import threading

from PIL import ImageTk

from web_server import WebServer, WebHandler
from connections_manager import ConnectionsManager
from qr_generator import generate_connection_qr
from devices_window import DevicesWindow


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


class PhoneMenu:
    """Menu per la connessione da telefono."""

    def __init__(self, parent_app):
        self.parent = parent_app
        self.web_server = None
        self.connections_manager = ConnectionsManager()

    def generate_qr_code(self):
        """Genera un QR code per la connessione web e lo mostra in una finestra."""
        self._qr_attempts = 0  # Azzeramento contatore tentativi
        # Mostra subito la finestra di caricamento (PRIMA di qualsiasi altra operazione)
        self._show_loading_window_immediate()
        
        # Avvia il server in un thread separato (in parallelo)
        server_thread = threading.Thread(target=self._start_server_async)
        server_thread.daemon = True
        server_thread.start()
        
        # Dopo una breve pausa, verifica se il server è pronto e procedi
        self.parent.root.after(200, self._check_server_and_generate_qr)
    
    def _start_server_async(self):
        """Avvia il server web in modo asincrono."""
        if self.web_server and self.web_server.is_running:
            return  # Server già attivo

        # Calcola l'IP locale prima di avviare il server
        local_ip = get_local_ip()
        
        if local_ip is None:
            self.parent.root.after(0, lambda: messagebox.showerror(
                "Errore IP",
                "Impossibile determinare l'indirizzo IP locale del computer.\\n\\nVerifica la connessione di rete."
            ))
            return
        
        try:
            self.web_server = WebServer(host=local_ip, port=8080, warehouse=self.parent.warehouse, connections_manager=self.connections_manager)
            self.web_server.start()
            
            self.parent.root.after(0, lambda: self.parent.status_label.config(
                text=f"Server web avviato su http://{local_ip}:8080"
            ))
        except OSError:
            self.web_server = None
            self.parent.root.after(0, lambda: messagebox.showerror(
                "Errore Server",
                "Impossibile avviare il server: la porta 8080 è già in uso. Chiudi le altre copie del programma e riprova."
            ))
    
    def _show_loading_window_immediate(self):
        """Mostra immediatamente una finestra di caricamento (senza URL, senza thread QR)."""
        self.loading_window = tk.Toplevel(self.parent.root)
        self.loading_window.title("Generazione QR")
        self.loading_window.geometry("300x150")
        self.loading_window.transient(self.parent.root)
        self.loading_window.grab_set()
        
        main_frame = ttk.Frame(self.loading_window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="Generazione QR Code...", font=('Helvetica', 12, 'bold')).pack(pady=10)
        
        progress = ttk.Progressbar(main_frame, mode='indeterminate')
        progress.pack(pady=10, fill=tk.X)
        progress.start(10)
        
        ttk.Label(main_frame, text="Avvio server e preparazione codice QR...", font=('Helvetica', 9), foreground='#666').pack(pady=5)
        
        # Forza l'aggiornamento dell'interfaccia per rendere visibile la finestra
        self.loading_window.update_idletasks()
    
    def _check_server_and_generate_qr(self):
        """Verifica se il server è pronto e procede con la generazione QR."""
        if not self.web_server or not self.web_server.is_running:
            # Se il server non è pronto, controlla il limite di tentativi
            self._qr_attempts += 1
            if self._qr_attempts >= 100:
                # Tempo scaduto: chiudi la finestra e smetti di riprovare
                if hasattr(self, 'loading_window') and self.loading_window.winfo_exists():
                    self.loading_window.destroy()
                messagebox.showerror("Errore Server", "Il server non è partito entro 5 secondi. Riprova.")
                return
            self.parent.root.after(50, self._check_server_and_generate_qr)
            return
        
        local_ip = get_local_ip()
        
        if local_ip is None:
            if hasattr(self, 'loading_window') and self.loading_window.winfo_exists():
                self.loading_window.destroy()
            messagebox.showerror("Errore IP", "Impossibile determinare l'indirizzo IP locale del computer.\n\nDa telefono: inserisci manualmente l'indirizzo IP del computer nella barra degli indirizzi.")
            return
        
        url = f"http://{local_ip}:8080?k={WebHandler.secret}"
        
        # Chiudi la finestra di caricamento e mostra il QR
        if hasattr(self, 'loading_window') and self.loading_window.winfo_exists():
            self.loading_window.destroy()
        
        # Mostra subito una finestra di caricamento per la generazione QR
        qr_loading = tk.Toplevel(self.parent.root)
        qr_loading.title("Generazione QR")
        qr_loading.geometry("300x150")
        qr_loading.transient(self.parent.root)
        qr_loading.grab_set()
        
        main_frame = ttk.Frame(qr_loading, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="Generazione QR Code...", font=('Helvetica', 12, 'bold')).pack(pady=10)
        
        progress = ttk.Progressbar(main_frame, mode='indeterminate')
        progress.pack(pady=10, fill=tk.X)
        progress.start(10)
        
        ttk.Label(main_frame, text="Creazione codice QR con l'IP locale...", font=('Helvetica', 9), foreground='#666').pack(pady=5)
        qr_loading.update_idletasks()
        
        # Genera il QR code in un thread separato
        def generate_qr_thread():
            try:
                img = generate_connection_qr(url, return_image=True)
                self.parent.root.after(0, lambda: self._show_qr_final(qr_loading, url, img))
            except Exception as e:
                self.parent.root.after(0, lambda: self._handle_qr_error(qr_loading, str(e)))
        
        threading.Thread(target=generate_qr_thread, daemon=True).start()
    
    def _show_qr_final(self, loading_window, url, img):
        """Mostra il QR code finale dopo la generazione."""
        if loading_window and loading_window.winfo_exists():
            loading_window.destroy()
        
        if img:
            self._show_qr_window(url, img)
        else:
            messagebox.showerror("Errore", "Impossibile generare il QR code. Verifica di aver installato i moduli necessari: pip install qrcode[pil]", parent=self.parent.root)
    
    def _handle_qr_error(self, loading_window, error_msg):
        """Gestisce gli errori nella generazione del QR."""
        if loading_window and loading_window.winfo_exists():
            loading_window.destroy()
        messagebox.showerror("Errore", f"Errore nella generazione del QR code: {error_msg}", parent=self.parent.root)
    
    def _show_qr_window(self, url, img):
        """Mostra una finestra con il QR code e l'indirizzo."""
        qr_window = tk.Toplevel(self.parent.root)
        qr_window.title("QR Code Connessione")
        qr_window.geometry("450x600")
        qr_window.transient(self.parent.root)
        qr_window.grab_set()
        
        max_size = (300, 300)
        resized_img = img.copy()
        resized_img.thumbnail(max_size)
        
        photo = ImageTk.PhotoImage(resized_img)
        
        main_frame = ttk.Frame(qr_window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="QR Code Connessione", font=('Helvetica', 16, 'bold')).pack(pady=(0, 20))
        
        qr_label = ttk.Label(main_frame, image=photo)
        qr_label.image = photo
        qr_label.pack(pady=10)
        
        ttk.Label(main_frame, text="Scansiona questo codice con il tuo telefono", font=('Helvetica', 10)).pack(pady=(10, 5))
        
        url_frame = ttk.LabelFrame(main_frame, text="Indirizzo Web", padding="10")
        url_frame.pack(fill=tk.X, padx=20, pady=20)
        
        url_label = ttk.Label(url_frame, text=url, font=('Courier', 12), foreground='blue')
        url_label.pack()
        
        def copy_url():
            qr_window.clipboard_clear()
            qr_window.clipboard_append(url)
            messagebox.showinfo("Copiato", "L'indirizzo è stato copiato negli appunti!", parent=qr_window)
        
        ttk.Button(main_frame, text="Copia Indirizzo", command=copy_url).pack(pady=5)
        
        instructions = """1. Apri il browser sul tuo telefono
2. Inserisci l'indirizzo qui sopra oppure scansiona il QR code
3. Potrai accedere al magazzino da qualsiasi dispositivo nella stessa rete"""
        
        ttk.Label(main_frame, text=instructions, font=('Helvetica', 9), justify=tk.LEFT, foreground='#666').pack(pady=10)
        
        ttk.Button(main_frame, text="Chiudi", command=qr_window.destroy).pack(pady=10)
    
    def show_connected_devices(self):
        """Mostra la finestra di gestione dispositivi connessi."""
        DevicesWindow(self.parent.root, self.connections_manager).show()

    def toggle_web_server(self):
        """Avvia o arresta il server web."""
        if self.web_server and self.web_server.is_running:
            self.web_server.stop()
            self.web_server = None
            self.parent.status_label.config(text="Server web arrestato")
            messagebox.showinfo("Server Web", "Server web arrestato")
        else:
            # Calcola l'IP locale prima di avviare il server
            local_ip = get_local_ip()
            
            if local_ip is None:
                messagebox.showerror("Errore IP", "Impossibile determinare l'indirizzo IP locale del computer.\n\nVerifica la connessione di rete.")
                return
            
            try:
                self.web_server = WebServer(host=local_ip, port=8080, warehouse=self.parent.warehouse, connections_manager=self.connections_manager)
                self.web_server.start()
                
                url = f"http://{local_ip}:8080?k={WebHandler.secret}"
                self.parent.status_label.config(text=f"Server web avviato su {url}")
                messagebox.showinfo("Server Web", f"Server web avviato!\n\nIndirizzo: {url}\n\nDa telefono: inserisci l'indirizzo IP del computer nella barra degli indirizzi")
            except OSError:
                self.web_server = None
                messagebox.showerror("Errore Server", "Impossibile avviare il server: la porta 8080 è già in uso. Chiudi le altre copie del programma e riprova.")
                return
