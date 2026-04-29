import os
import sqlite3

HYDRA_DIR = os.path.expanduser('~/.hydra_chat')
DB_PATH = os.path.join(HYDRA_DIR, 'hydra_data.db')

def reset():
    if os.path.exists(DB_PATH):
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute('DELETE FROM chat_history')
            conn.commit()
            cursor.execute('VACUUM')
            conn.commit()
            print("Cronologia delle chat eliminata correttamente. Gli account sono stati preservati.")
        except Exception as e:
            print(f"Errore durante l'eliminazione delle chat: {e}")
        finally:
            if 'conn' in locals() and conn:
                conn.close()
    else:
        print("Nessun database da pulire.")

if __name__ == "__main__":
    reset()
