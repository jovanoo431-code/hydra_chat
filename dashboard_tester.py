import asyncio
from playwright.async_api import async_playwright, Page, BrowserContext, Browser
import db_manager
import playwright_stealth

async def apply_stealth(page):
    try:
        from playwright_stealth import stealth_async
        await stealth_async(page)
    except:
        pass

# Agenti per coerenza
import hashlib
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
]

class DashboardTester:
    def __init__(self, session_data_json: str, email="default"):
        self.session_data_json = session_data_json
        self.email = email
        self.browser: Browser = None
        self.context: BrowserContext = None
        self.page: Page = None
        self._playwright = None

    async def start(self):
        self._playwright = await async_playwright().start()
        
        chrome_args = [
            "--disable-blink-features=AutomationControlled",
            "--disable-infobars",
            "--window-position=0,0",
            "--start-maximized"
        ]
        
        try:
            self.browser = await self._playwright.chromium.launch(
                channel="chrome", 
                headless=False,
                args=chrome_args
            )
        except Exception:
            self.browser = await self._playwright.chromium.launch(
                channel="msedge", 
                headless=False,
                args=chrome_args
            )

        import json
        state = json.loads(self.session_data_json) if isinstance(self.session_data_json, str) else self.session_data_json
        
        # Coerenza UA
        email_hash = int(hashlib.md5(self.email.encode('utf-8')).hexdigest(), 16)
        consistent_ua = USER_AGENTS[email_hash % len(USER_AGENTS)]

        self.context = await self.browser.new_context(
            storage_state=state,
            viewport={"width": 1280, "height": 800},
            user_agent=consistent_ua
        )
        self.page = await self.context.new_page()
        await apply_stealth(self.page)
        await asyncio.sleep(2)

    async def run_chat_test(self, prompt: str, file_path: str = None) -> str:
        if file_path:
            import os
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    file_content = f.read()
                
                filename = os.path.basename(file_path)
                ext = filename.split('.')[-1].lower() if '.' in filename else 'text'
                file_injection = f"Reference Source ({ext.upper()}):\n\n```{ext}\n{file_content}\n```\n\n"
                prompt = file_injection + prompt
                print(f"[*] Dashboard: File '{filename}' injected into prompt.")
            except Exception as e:
                print(f"Error reading file in Dashboard: {e}")

        try:
            await self.page.goto("https://chatgpt.com", wait_until="domcontentloaded")
            await asyncio.sleep(3)
            
            # Chiudi eventuali popup di benvenuto
            try:
                await self.page.keyboard.press("Escape")
                await asyncio.sleep(1)
            except: pass

            input_selector = 'textarea, #prompt-textarea, div[contenteditable="true"]'
            await self.page.wait_for_selector(input_selector, timeout=15000)
            
            # Inserimento testo pulito
            await self.page.click(input_selector)
            await self.page.keyboard.insert_text(prompt)
            await asyncio.sleep(1)
            await self.page.keyboard.press("Enter")
            
            print("[*] Messaggio inviato a ChatGPT.")
            
            # Attendi l'inizio della risposta
            await self.page.wait_for_selector(".prose, .markdown, .message-in", timeout=15000)
            
            # Ciclo di lettura dinamica (molto simile a Claude)
            last_text = ""
            stable_count = 0
            for _ in range(60): 
                await asyncio.sleep(1.5)
                
                # Verifica se sta ancora generando (cerca il bottone 'Stop' o lo spinner)
                is_generating = await self.page.evaluate('''() => {
                    const btns = Array.from(document.querySelectorAll('button'));
                    return btns.some(b => b.innerText.toLowerCase().includes('stop') || b.getAttribute('aria-label') === 'Stop generating');
                }''')
                
                current_text = await self.page.evaluate('''() => {
                    const articles = document.querySelectorAll('article');
                    if (articles.length === 0) return "";
                    const lastArticle = articles[articles.length - 1];
                    const assistantMsg = lastArticle.querySelector('.prose, .markdown');
                    return assistantMsg ? assistantMsg.innerText : "";
                }''')
                
                if current_text.strip():
                    if not is_generating:
                        if current_text == last_text:
                            stable_count += 1
                            if stable_count >= 3:
                                return current_text
                        else:
                            last_text = current_text
                            stable_count = 0
                    else:
                        last_text = current_text
                        stable_count = 0
                        
            return last_text if last_text else "Error: Response timeout."
            
        except Exception as e:
            return f"Dashboard UI error: {str(e)}"

    async def stop(self):
        try:
            if self.browser:
                await self.browser.close()
            if self._playwright:
                await self._playwright.stop()
        except:
            pass

def format_messages_to_text(messages: list) -> str:
    text = ""
    for msg in messages:
        role = "Utente" if msg['role'] == 'user' else "Assistente"
        text += f"{role}: {msg['content']}\n\n"
    return text

async def simulate_user_flow(account_record: dict, messages: list) -> str:
    session_data = account_record.get('session_data') 
    file_path = messages[-1].get('file_path')
    tester = DashboardTester(session_data_json=session_data)
    try:
        await tester.start()
        formatted_prompt = format_messages_to_text(messages)
        response_text = await asyncio.wait_for(
            tester.run_chat_test(formatted_prompt, file_path),
            timeout=60.0 
        )
        return response_text
    except Exception as e:
        raise TimeoutError(f"Dashboard UI error: {e}")
    finally:
        await tester.stop()
