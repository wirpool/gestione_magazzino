#!/usr/bin/env python3
"""Generatore di QR code per la connessione telefono."""

import tempfile
import os


def generate_connection_qr(url, filename='connection_qr.png', return_image=False):
    """
    Genera un QR code che punta all'URL fornito.
    
    Args:
        url: L'URL da codificare nel QR code
        filename: Nome del file di output
        return_image: Se True, restituisce l'oggetto Image invece del percorso
    
    Returns:
        Path del file QR code generato o oggetto Image, None in caso di errore
    """
    try:
        import qrcode
        from PIL import Image
        
        # Genera il QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=5,
            border=4,
        )
        qr.add_data(url)
        qr.make(fit=True)
        
        # Crea l'immagine
        img = qr.make_image(fill_color="black", back_color="white")
        
        if return_image:
            return img
        
        # Salva in una posizione temporanea o nella cartella del progetto
        filepath = os.path.join(os.path.dirname(__file__), filename)
        img.save(filepath)
        
        return filepath
    
    except ImportError:
        print("Errore: modulo qrcode non installato")
        print("Eseguire: pip install qrcode[pil]")
        return None
    except Exception as e:
        print(f"Errore nella generazione del QR code: {e}")
        return None


def show_qr_preview(url):
    """
    Mostra un'anteprima del QR code (per debugging).
    
    Args:
        url: L'URL da codificare nel QR code
    
    Returns:
        Path del file QR code generato
    """
    filepath = generate_connection_qr(url, 'connection_qr_preview.png')
    
    if filepath and os.path.exists(filepath):
        try:
            from PIL import Image
            img = Image.open(filepath)
            img.show(title="QR Code Connessione")
        except Exception as e:
            print(f"Errore nell'anteprima: {e}")
    
    return filepath