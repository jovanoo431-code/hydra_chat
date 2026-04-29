import os
import sys

# --- FORZA IL PERCORSO PER PYINSTALLER ---
# Assicura che i moduli locali vengano trovati sia nell'IDE che nell'EXE
if getattr(sys, 'frozen', False):
    # PyInstaller crea una cartella temporanea e memorizza il percorso in _MEIPASS
    application_path = sys._MEIPASS
    # Aggiungiamo anche la cartella dove risiede l'eseguibile per caricare file esterni (db)
    exe_dir = os.path.dirname(sys.executable)
    if application_path not in sys.path:
        sys.path.append(application_path)
    if exe_dir not in sys.path:
        sys.path.append(exe_dir)
else:
    application_path = os.path.dirname(os.path.abspath(__file__))
    if application_path not in sys.path:
        sys.path.append(application_path)

# FIX ANTI-CRASH PER L'EXE SENZA CONSOLE
if sys.platform == "win32" and sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
    sys.stderr = open(os.devnull, "w")

import threading
import webview
import uvicorn
import time

# Necessary for PyInstaller to find absolute path to static folder
def get_resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = application_path
    return os.path.join(base_path, relative_path)

import db_manager
from hydra_engine import app

def run_server():
    db_manager.init_db()
    # Run the uvicorn instance without hot-reload for EXE packaging
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="error")

# --- L'API PER I DOWNLOAD NATIVI DI WINDOWS ---
class DesktopAPI:
    def save_file_dialog(self, filename, content):
        try:
            window = webview.windows[0]
            result = window.create_file_dialog(
                webview.SAVE_DIALOG, 
                save_filename=filename
            )
            if result:
                file_path = result[0]
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                return True
            return False
        except Exception as e:
            print(f"Errore durante il salvataggio: {e}")
            return False

if __name__ == '__main__':
    # Start web server on daemon thread
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    
    # --- ATTESA INTELLIGENTE (non un sleep fisso) ---
    # Aspettiamo attivamente che il server su porta 8000 sia pronto a rispondere
    import socket as _socket
    max_wait = 30  # secondi massimi di attesa
    waited = 0
    print("[BOOT] Attendo che il server sia pronto...")
    while waited < max_wait:
        try:
            with _socket.create_connection(("127.0.0.1", 8000), timeout=1):
                print(f"[BOOT] Server pronto dopo {waited}s!")
                break
        except OSError:
            time.sleep(0.5)
            waited += 0.5
    else:
        print("[BOOT] ATTENZIONE: Server non risponde dopo 30s, avvio comunque la finestra.")

    api = DesktopAPI() # Inizializza il ponte

    # Create the full desktop wrapper
    window = webview.create_window(
        title='Hydra-Chat Dashboard',
        url='http://127.0.0.1:8000',
        width=1200,
        height=800,
        min_size=(800, 600),
        js_api=api, # <-- AGGANCIA IL PONTE ALL'INTERFACCIA
        text_select=True
    )
    
    # Launch Loop
    webview.start()