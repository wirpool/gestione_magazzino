#!/usr/bin/env python3
"""Finestra di gestione dispositivi connessi."""

import tkinter as tk
from tkinter import ttk, messagebox


class DevicesWindow:
    """Finestra per la gestione dei dispositivi connessi."""

    def __init__(self, parent_root, connections_manager):
        self.parent_root = parent_root
        self.connections_manager = connections_manager

    def show(self):
        """Mostra la finestra di gestione dispositivi connessi."""
        devices_window = tk.Toplevel(self.parent_root)
        devices_window.title("Dispositivi Connessi")
        devices_window.geometry("600x400")
        devices_window.transient(self.parent_root)
        devices_window.grab_set()

        main_frame = ttk.Frame(devices_window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main_frame, text="Dispositivi Connessi al Server Web", font=('Helvetica', 12, 'bold')).pack(pady=10)

        list_frame = ttk.Frame(main_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        columns = ('ID', 'Dispositivo', 'Tipo', 'IP', 'Connesso', 'Ultima Attività')
        tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor=tk.CENTER)

        tree.column('Dispositivo', width=150, anchor=tk.W)
        tree.column('IP', width=120, anchor=tk.W)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree.configure(yscrollcommand=scrollbar.set)

        connections = self.connections_manager.get_connections()
        for conn in connections:
            tree.insert('', tk.END, values=(
                conn['id'],
                conn['device_name'],
                conn['device_type'],
                conn['ip_address'] or '-',
                conn['connected_at'],
                conn['last_activity']
            ))

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=10)

        def refresh_devices():
            for item in tree.get_children():
                tree.delete(item)
            connections = self.connections_manager.get_connections()
            for conn in connections:
                tree.insert('', tk.END, values=(
                    conn['id'],
                    conn['device_name'],
                    conn['device_type'],
                    conn['ip_address'] or '-',
                    conn['connected_at'],
                    conn['last_activity']
                ))

        def remove_device():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Attenzione", "Selezionare un dispositivo da rimuovere.")
                return

            item = tree.item(selection[0])
            device_id = item['values'][0]

            if messagebox.askyesno("Conferma rimozione", f"Rimuovere il dispositivo {device_id}?"):
                self.connections_manager.remove_connection(device_id)
                refresh_devices()

        def clear_all():
            if messagebox.askyesno("Conferma", "Rimuovere tutti i dispositivi connessi?"):
                self.connections_manager.clear_connections()
                refresh_devices()

        ttk.Button(btn_frame, text="Ricarica", command=refresh_devices).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Rimuovi Selezione", command=remove_device).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Rimuovi Tutti", command=clear_all).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Chiudi", command=devices_window.destroy).pack(side=tk.RIGHT, padx=5)