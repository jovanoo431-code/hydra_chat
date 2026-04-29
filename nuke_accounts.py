import os
import sqlite3

HYDRA_DIR = os.path.expanduser('~/.hydra_chat')
DB_PATH = os.path.join(HYDRA_DIR, 'hydra_data.db')

def nuke():
    if not os.path.exists(DB_PATH):
        print("Database non trovato.")
        return
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Elimina i primi 10 account (o quelli più vecchi)
    cursor.execute('DELETE FROM accounts WHERE id IN (SELECT id FROM accounts ORDER BY id ASC LIMIT 10)')
    conn.commit()
    print(f"Distrutti {cursor.rowcount} account vecchi.")
    conn.close()

if __name__ == "__main__":
    nuke()
