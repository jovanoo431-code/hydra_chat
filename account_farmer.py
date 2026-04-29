import asyncio
import random
import string
import re
from playwright.async_api import async_playwright
import db_manager

TARGET_URL = "https://use.ai"
PROVIDER_NAME = "UseAI_Elite"

class HydraFarmer:
    def get_fake_email(self):
        # Visto che non c'è verifica, usiamo una finta gmail così non bloccano i domini strani!
        username = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
        email = f"{username}@gmail.com"
        print(f"[+] Generata finta email intoccabile: {email}")
        return email

    async def farm_account(self):
        email = self.get_fake_email()
        
        async with async_playwright() as p:
            # --- FIX PYINSTALLER: Cerchiamo l'eseguibile stabile fuori dalla cartella Temp ---
            import os
            possible_paths = [
                os.path.expandvars(r"%LOCALAPPDATA%\ms-playwright\chromium-1208\chrome-win64\chrome.exe"),
                os.path.expandvars(r"%USERPROFILE%\AppData\Local\ms-playwright\chromium-1208\chrome-win64\chrome.exe"),
                # Fallback generico se la versione cambia
                os.path.expandvars(r"%LOCALAPPDATA%\ms-playwright\chromium-*\chrome-win64\chrome.exe")
            ]
            
            executable_path = None
            import glob
            for p_path in possible_paths:
                matches = glob.glob(p_path)
                if matches:
                    executable_path = matches[0]
                    break
            
           # 🛡️ PROTEZIONE IDENTITÀ: Generazione User-Agent coerente basata sull'email (come nel tester!)
            import hashlib
            USER_AGENTS = [
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
            ]
            email_hash = int(hashlib.md5(email.encode('utf-8')).hexdigest(), 16)
            consistent_ua = USER_AGENTS[email_hash % len(USER_AGENTS)]

            # 👻 TRUCCO SPETTRO: Muove la finestra fuori dallo schermo (-32000px) invece di usare headless=True (che farebbe scattare l'antibot)
            ghost_args = ["--window-size=1280,800", "--window-position=-32000,-32000"]
            
            if executable_path:
                print(f"[+] Uso Playwright da: {executable_path}")
                browser = await p.chromium.launch(executable_path=executable_path, headless=False, args=ghost_args)
            else:
                print("[!] Browser stabile non trovato, provo lancio standard...")
                browser = await p.chromium.launch(headless=False, args=ghost_args)
                
            context = await browser.new_context(
                viewport={"width": 1280, "height": 800},
                user_agent=consistent_ua
            )
            page = await context.new_page()
            
            try:
                print(f"[*] Navigazione verso {TARGET_URL}...")
                await page.goto(TARGET_URL, wait_until="domcontentloaded", timeout=45000)
                await asyncio.sleep(3)
                
                # 1. CLICCA SU ACCEDI
                print("[*] Cerco il bottone di Login/Accedi...")
                login_btn = page.locator('a, button, span, div.button').filter(has_text=re.compile(r"(sign up|log in|sign in|get started|accedi|registrati|login|entra)", re.I)).first
                await login_btn.click()
                await asyncio.sleep(3)

                # 2. CLICCA SU "CONTINUA CON EMAIL"
                print("[*] Cerco l'opzione 'Continua con email'...")
                try:
                    email_btn = page.locator('button, div[role="button"], a').filter(has_text=re.compile(r"email", re.I)).last
                    await email_btn.click(timeout=5000)
                except Exception:
                    await page.get_by_text(re.compile(r"email", re.I)).last.click()
                await asyncio.sleep(2)
                
                # 3. INSERISCE L'EMAIL E CONTINUA
                print(f"[*] Inserimento email...")
                email_input = page.locator('input[type="email"], input[name*="email"]').last
                await email_input.fill(email)
                await asyncio.sleep(1)
                
                print("[*] Clicco Continua...")
                continue_btn = page.locator('button').filter(has_text=re.compile(r"(continue|continua|avanti|next|sign|log|invia)", re.I)).last
                await continue_btn.click()
                
                # 4. IL MOMENTO MAGICO: ASPETTA LA DASHBOARD
                # Visto che non c'è verifica, aspettiamo solo che carichi la pagina principale e il popup
                print("[*] Login bypassato! Attendo 8 secondi che si carichi il popup di pagamento...")
                await asyncio.sleep(8)
                
                # 5. GESTIONE DEL POPUP DI PAGAMENTO
                print("[*] Tento di chiudere il popup...")
                await page.keyboard.press("Escape") # Prima mossa: ESCAPE
                await asyncio.sleep(1)
                
                # Seconda mossa: Se c'è una X da qualche parte, la clicca
                try:
                    close_btn = page.locator('button, svg').filter(has_text=re.compile(r"(^x$|chiudi|close|no grazie|skip|salta|cancel|later)", re.I)).last
                    if await close_btn.is_visible(timeout=2000):
                        await close_btn.click()
                        print("[+] Popup chiuso con tasto a schermo.")
                except:
                    pass
                
                # Terza mossa: Clicca fuori dal popup (in alto a sinistra)
                try:
                    await page.mouse.click(10, 10)
                except:
                    pass
                
                # 6. CAMBIO MODELLO IN OPENAI
                print("[*] Cerco di aprire il menu a tendina per cambiare modello...")
                try:
                    # Selettore robusto per trovare il bottone del modello
                    model_selector = page.locator('button, div[role="button"]').filter(has_text=re.compile(r"(gpt|claude|model|openai|sonnet|chat|assistant)", re.I)).first
                    
                    if not await model_selector.is_visible(timeout=3000):
                        print("[!] Selettore testuale non trovato, tento approccio strutturale (header/sticky)...")
                        # Cerca il primo bottone nell'header o una barra fissa
                        model_selector = page.locator('header button, .sticky button, [class*="header"] button').first

                    # Usa click forzato se qualcosa copre il bottone
                    await model_selector.click(force=True, timeout=5000)
                    print("[*] Menu a tendina aperto con successo!")
                    await asyncio.sleep(2)
                    
                    # Cerca il tasto OpenAI nel menu apparso
                    openai_btn = page.locator('text=OpenAI').first
                    if not await openai_btn.is_visible(timeout=2000):
                        print("[!] Testo 'OpenAI' non trovato. Tento click su 'GPT'...")
                        openai_btn = page.locator('text=GPT').first
                        
                    await openai_btn.click(force=True, timeout=5000)
                    print("[+] Modello OpenAI selezionato!")
                    await asyncio.sleep(2)
                except Exception as e:
                    print(f"⚠️ Errore nel cambio modello: {e}")
                    raise Exception("Impossibile selezionare OpenAI. Account scartato.")
                
                # 7. SALVATAGGIO COOKIE NEL DB (Con stabilizzazione)
                print("[*] Stabilizzazione sessione prima del salvataggio...")
                await asyncio.sleep(4) # Lasciamo che Use.ai scriva i token finali nel LocalStorage
                
                # Chiudiamo prima la pagina per forzare il flush dei dati nel context
                await page.close()
                
                state = await context.storage_state()
                db_manager.upsert_account(PROVIDER_NAME, email, state)
                
                # Chiusura pulita delle istanze
                await context.close()
                await browser.close()
                
                print(f"✅ [SUCCESSO TOTALE] Account pronto all'uso: {email}")
                return True
            except Exception as e:
                print(f"[-] Errore durante il farming: {e}")
                return False

if __name__ == "__main__":
    import time
    import db_manager
    farmer = HydraFarmer()
    print("👻 [HYDRA-FARMER] Avviato Demone Spettro Indipendente.")
    while True:
        try:
            # Controlla l'inventario locale
            accounts = db_manager.get_available_accounts()
            
            if len(accounts) < 200:
                print(f"[*] Munizioni basse ({len(accounts)}/200). Avvio farming silenzioso fuori schermo...")
                asyncio.run(farmer.farm_account())
                print("[*] Account creato. Piccola pausa di stabilizzazione...")
                time.sleep(15)
            else:
                # Se abbiamo il caricatore pieno, non stressiamo il sito e dormiamo per 1 minuto
                time.sleep(60)
        except KeyboardInterrupt:
            print("[!] Demone fermato dall'utente.")
            break
        except Exception as e:
            print(f"[-] Errore nel ciclo principale: {e}. Riprovo tra 30 secondi...")
            time.sleep(30)