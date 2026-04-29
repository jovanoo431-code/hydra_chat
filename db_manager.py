import sqlite3
import json
from datetime import datetime
import os

HYDRA_DIR = os.path.expanduser('~/.hydra_chat')
os.makedirs(HYDRA_DIR, exist_ok=True)
DB_PATH = os.path.join(HYDRA_DIR, 'hydra_data.db')

def init_db():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        # Tabella Account
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                provider_name TEXT,
                email TEXT,
                session_data TEXT,
                is_rate_limited BOOLEAN DEFAULT 0,
                last_used TIMESTAMP
            )
        ''')
        # Tabella Cronologia Chat
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT,
                role TEXT,
                content TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
    except Exception as e:
        print(f"Error initializing database: {e}")
    finally:
        if 'conn' in locals() and conn:
            conn.close()

def upsert_account(provider_name: str, email: str, session_data: dict):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        session_data_json = json.dumps(session_data)
        now = datetime.now().isoformat()
        
        cursor.execute('SELECT id FROM accounts WHERE provider_name = ? AND email = ?', (provider_name, email))
        row = cursor.fetchone()
        
        if row:
            cursor.execute('''
                UPDATE accounts SET session_data = ?, last_used = ?, is_rate_limited = 0
                WHERE id = ?
            ''', (session_data_json, now, row[0]))
        else:
            cursor.execute('''
                INSERT INTO accounts (provider_name, email, session_data, is_rate_limited, last_used)
                VALUES (?, ?, ?, 0, ?)
            ''', (provider_name, email, session_data_json, now))
        conn.commit()
    except Exception as e:
        print(f"Error upserting account: {e}")
    finally:
        if 'conn' in locals() and conn:
            conn.close()

def get_available_accounts():
    """Recupera gli account pronti all'uso, con AUTO-SBLOCCO dopo 4 ore dal Rate Limit."""
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row 
        cursor = conn.cursor()
        
        # Preleviamo tutti gli account
        cursor.execute('SELECT * FROM accounts ORDER BY last_used ASC')
        rows = cursor.fetchall()
        
        available = []
        for row in rows:
            acc = dict(row)
            if not acc['is_rate_limited']:
                available.append(acc)
            else:
                # 🧠 SMART LIMIT CHECK: Sono passate 4 ore (14400 secondi)?
                try:
                    last_used_time = datetime.fromisoformat(acc['last_used'])
                    seconds_passed = (datetime.now() - last_used_time).total_seconds()
                    
                    if seconds_passed > 14400:
                        # Sblocca silenziosamente nel DB
                        cursor.execute('UPDATE accounts SET is_rate_limited = 0 WHERE id = ?', (acc['id'],))
                        conn.commit()
                        acc['is_rate_limited'] = 0  # Aggiorna l'oggetto in memoria
                        available.append(acc)       # Aggiungilo a quelli pronti!
                        print(f"🔄 Account {acc['email']} auto-sbloccato (Tempo di cooldown terminato).")
                except Exception as e:
                    pass
                    
        return available
    except Exception as e:
        print(f"Error retrieving available accounts: {e}")
        return []
    finally:
        if 'conn' in locals() and conn:
            conn.close()

def mark_account_limited(account_id: int):
    """Segna un account come limitato così la Hydra lo salta al prossimo giro."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('UPDATE accounts SET is_rate_limited = 1 WHERE id = ?', (account_id,))
        conn.commit()
        print(f"⚠️ Account {account_id} segnato come limitato (Rate Limit).")
    except Exception as e:
        print(f"Error marking account: {e}")
    finally:
        if 'conn' in locals() and conn:
            conn.close()

def update_last_used(account_id: int):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute('UPDATE accounts SET last_used = ? WHERE id = ?', (now, account_id))
        conn.commit()
    except Exception as e:
        print(f"Error updating last used: {e}")
    finally:
        if 'conn' in locals() and conn:
            conn.close()

def save_message(conversation_id: str, role: str, content: str):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO chat_history (conversation_id, role, content)
            VALUES (?, ?, ?)
        ''', (conversation_id, role, content))
        conn.commit()
    except Exception as e:
        print(f"Error saving message: {e}")
    finally:
        if 'conn' in locals() and conn:
            conn.close()

def get_recent_context(conversation_id: str, limit: int = 15):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT role, content FROM chat_history 
            WHERE conversation_id = ?
            ORDER BY timestamp DESC LIMIT ?
        ''', (conversation_id, limit))
        rows = cursor.fetchall()
        rows.reverse()
        return [{"role": r[0], "content": r[1]} for r in rows]
    except Exception as e:
        return []
    finally:
        if 'conn' in locals() and conn:
            conn.close()

def get_all_conversations():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT conversation_id, content, MIN(timestamp) as start_time
            FROM chat_history WHERE role = 'user'
            GROUP BY conversation_id ORDER BY start_time DESC
        ''')
        rows = cursor.fetchall()
        return [{"id": r[0], "title": r[1][:40] + "..." if len(r[1]) > 40 else r[1]} for r in rows]
    except:
        return []
    finally:
        if 'conn' in locals() and conn:
            conn.close()

def delete_conversation(conversation_id: str):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM chat_history WHERE conversation_id = ?', (conversation_id,))
        conn.commit()
    except:
        pass
    finally:
        if 'conn' in locals() and conn:
            conn.close()

def rename_conversation(conversation_id: str, new_title: str):
    # Poiché il titolo è derivato dal primo messaggio, rinominare significa aggiornare il contenuto del primo messaggio
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE chat_history SET content = ? 
            WHERE id = (SELECT id FROM chat_history WHERE conversation_id = ? AND role = 'user' ORDER BY timestamp ASC LIMIT 1)
        ''', (new_title, conversation_id))
        conn.commit()
    except:
        pass
    finally:
        if 'conn' in locals() and conn:
            conn.close()

def get_all_accounts():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM accounts')
        rows = cursor.fetchall()
        return rows
    except:
        return []
    finally:
        if 'conn' in locals() and conn:
            conn.close()

def get_chat_history(conversation_id: str):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # ⚡ IL FIX È QUI: Abbiamo aggiunto (conversation_id,) alla fine della query
        cursor.execute('''
            SELECT role, content FROM chat_history 
            WHERE conversation_id = ? ORDER BY timestamp ASC
        ''', (conversation_id,))
        
        rows = cursor.fetchall()
        return [{"role": r[0], "content": r[1]} for r in rows]
    except Exception as e:
        print(f"Errore caricamento cronologia: {e}")
        return []
    finally:
        if 'conn' in locals() and conn:
            conn.close()

def reset_all_accounts_limit():
    """Reset di tutti i limiti per tutti gli account."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('UPDATE accounts SET is_rate_limited = 0')
        conn.commit()
        print("✅ Tutti gli account sono stati sbloccati.")
    except Exception as e:
        print(f"Error resetting accounts: {e}")
    finally:
        if 'conn' in locals() and conn:
            conn.close()

def clear_all_history():
    """Elimina COMPLETAMENTE tutta la cronologia chat dal database."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM chat_history')
        conn.commit()
        print("[DATABASE] Cronologia chat svuotata completamente.")
    except Exception as e:
        print(f"Errore durante la pulizia del database: {e}")
    finally:
        if 'conn' in locals() and conn:
            conn.close()

def burn_kamikaze_account(account_id: int):
    """Elimina definitivamente l'account dopo l'uso (Kamikaze Mode)."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM accounts WHERE id = ?', (account_id,))
        conn.commit()
        print(f"🔥 [KAMIKAZE] Account ID {account_id} eliminato definitivamente dal database.")
    except Exception as e:
        print(f"Errore durante l'eliminazione dell'account: {e}")
    finally:
        if 'conn' in locals() and conn:
            conn.close()

if __name__ == "__main__":
    init_db()
    print("Database Hydra inizializzato correttamente.")