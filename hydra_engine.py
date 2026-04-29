from fastapi import FastAPI, HTTPException, BackgroundTasks, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, StreamingResponse
from pydantic import BaseModel
from typing import Optional
import account_farmer # Importiamo il tuo nuovo Farmer
import httpx
import html as html_lib
from datetime import datetime
import uuid
import json
import os
import sys
import asyncio
import socket
import psutil
import shutil
import subprocess
import base64
import logging
from logging.handlers import RotatingFileHandler
import re

def extract_clean_json(text):
    if not isinstance(text, str):
        return text
    text = text.strip()
    text = text.replace("\\)", ")").replace("\\(", "(")
    
    # Remove markdown formatting if present
    text = re.sub(r"^```(?:json|html|javascript)?\s*\n?", "", text, flags=re.IGNORECASE | re.MULTILINE)
    text = re.sub(r"\n?```$", "", text)
    text = text.strip()
    
    start_idx = -1
    for i, char in enumerate(text):
        if char in ('{', '['):
            start_idx = i
            break
            
    if start_idx == -1:
        return text # Nessun JSON trovato
        
    start_char = text[start_idx]
    end_char = '}' if start_char == '{' else ']'
    
    bracket_count = 0
    end_idx = -1
    in_string = False
    escape = False
    
    for i in range(start_idx, len(text)):
        char = text[i]
        
        if escape:
            escape = False
            continue
            
        if char == '\\':
            escape = True
            continue
            
        if char == '"':
            in_string = not in_string
            continue
            
        if not in_string:
            if char == start_char:
                bracket_count += 1
            elif char == end_char:
                bracket_count -= 1
                if bracket_count == 0:
                    end_idx = i
                    break
                    
    if end_idx != -1:
        return text[start_idx:end_idx+1]
        
    return text

# ── 0. DIAGNOSTICA: LOGGING SU FILE ──
LOG_DIR = os.path.expanduser('~/.hydra_chat')
UPLOAD_DIR = os.path.join(LOG_DIR, 'uploads')
os.makedirs(LOG_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, 'hydra_debug.log')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        RotatingFileHandler(LOG_FILE, maxBytes=1024*1024*5, backupCount=2, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("HydraEngine")
logger.info("Hydra-Chat Elite Engine in fase di avvio...")

# Import dei moduli locali
import db_manager
import rich_text_tester
import dashboard_tester
import godmod3_engine  # ── G0DM0D3 Jailbreak + Parseltongue + STM ──

# ── 1. STABILITÀ: FORCE RELEASE PORTA 8000 ──
def force_release_port(port: int):
    """Cerca e termina processi sulla porta specificata (solo Windows)"""
    try:
        from psutil import (process_iter, AccessDenied, NoSuchProcess)
        current_pid = os.getpid()
        for proc in process_iter(['pid', 'name']):
            try:
                # Salta noi stessi e i processi core di Windows (PID 0 e 4)
                if proc.pid == current_pid or proc.pid in [0, 4]: continue
                for conn in proc.connections(kind='inet'):
                    if conn.laddr.port == port:
                        print(f"[BOOT] Trovato conflitto sulla porta {port}. Termino PID {proc.pid} ({proc.name()})...")
                        proc.terminate()
                        proc.wait(timeout=3)
            except (AccessDenied, NoSuchProcess, AttributeError):
                continue
    except Exception as e:
        print(f"[BOOT] Errore durante il force-release: {e}")

# Chiamata al boot
force_release_port(8000)

# ── 2. MODELLI DATI ──
class ChatRequest(BaseModel):
    messages: list[dict]
    conversation_id: Optional[str] = None
    model: Optional[str] = "sonnet" # ⚡ AGGIUNTO IL MODELLO
    stream: Optional[bool] = False  # ⚡ OPENAI-COMPAT: supporto streaming SSE
    # ── G0DM0D3 / OpenRouter extra fields (accettati, ignorati o mappati) ──
    openrouter_api_key: Optional[str] = None
    max_tokens: Optional[int] = None
    temperature: Optional[float] = None
    top_p: Optional[float] = None
    frequency_penalty: Optional[float] = None
    presence_penalty: Optional[float] = None
    godmode: Optional[bool] = False
    autotune: Optional[bool] = True
    parseltongue: Optional[bool] = True
    stm_modules: Optional[list] = None
    contribute_to_dataset: Optional[bool] = False
    tier: Optional[str] = None
    strategy: Optional[str] = None


# ── MAPPATURA MODELLI OPENROUTER → HYDRA (Use.ai) ──
_OPENROUTER_MAP = {
    # Claude
    "anthropic/claude-3.5-sonnet": "Sonnet", "anthropic/claude-3-sonnet": "Sonnet",
    "anthropic/claude-sonnet-4": "Sonnet", "anthropic/claude-sonnet-4-5": "Sonnet",
    "anthropic/claude-3.5-haiku": "Haiku", "anthropic/claude-haiku-4-5": "Haiku",
    "anthropic/claude-3-opus": "Opus", "anthropic/claude-opus-4": "Opus",
    "anthropic/claude-opus-4-5": "Opus",
    # GPT
    "openai/gpt-4o": "GPT-4o", "openai/gpt-4": "GPT-4", "openai/gpt-4-turbo": "GPT-4",
    "openai/gpt-4.5-preview": "GPT-4", "openai/gpt-5": "GPT-5",
    "openai/gpt-5.5": "OpenAI GPT 5.5",
    "openai/o1-preview": "o1", "openai/o3": "o3",
    # Gemini
    "google/gemini-2.5-flash": "Gemini", "google/gemini-2.5-pro": "Gemini",
    "google/gemini-pro-1.5": "Gemini",
    # Fallback generici
    "ultraplinian/fast": "Sonnet", "ultraplinian/standard": "Sonnet",
    "ultraplinian/full": "Sonnet", "consortium/fast": "Sonnet",
}

def map_model_to_hydra(model_str: str) -> str:
    """Converte un model ID OpenRouter nel nome che Use.ai riconosce nel dropdown."""
    if not model_str:
        return "sonnet"
    # Lookup diretto
    if model_str in _OPENROUTER_MAP:
        return _OPENROUTER_MAP[model_str]
    ml = model_str.lower()
    if "opus" in ml:      return "Opus"
    if "haiku" in ml:     return "Haiku"
    if "sonnet" in ml or "claude" in ml: return "Sonnet"
    if "gpt-5.5" in ml or "gpt55" in ml: return "OpenAI GPT 5.5"
    if "gpt-5" in ml or "gpt5" in ml or "gpt53" in ml or "gpt54" in ml: return "GPT-5"
    if "o3" in ml:        return "o3"
    if "o1" in ml:        return "o1"
    if "gpt-4o" in ml:    return "GPT-4o"
    if "gpt-4" in ml or "gpt4" in ml:   return "GPT-4"
    if "gemini" in ml:    return "Gemini"
    if "ultraplinian" in ml or "consortium" in ml: return "Sonnet"
    return model_str  # già un nome Hydra nativo: passa diretto

class OrchestratorRequest(BaseModel):
    prompt: str
    conversation_id: Optional[str] = None
    node_count: Optional[int] = 3
    model: Optional[str] = "sonnet"

class ExecuteRequest(BaseModel):
    prompt_original: str
    tasks: list[dict]
    conversation_id: Optional[str] = None
    model: Optional[str] = "sonnet"

class RenameRequest(BaseModel):
    title: str

class IndexRequest(BaseModel):
    directory_path: str

class ResearchRequest(BaseModel):
    query: str              # es. "autodoc.it" oppure "sito ecommerce ricambi auto"
    url: Optional[str] = None  # URL diretto opzionale

class WPPreviewRequest(BaseModel):
    files: dict             # { 'style.css': '...', 'front-page.php': '...' }
    theme_name: str = "Hydra Theme"

# ── STORAGE IN-MEMORY PER LA PREVIEW ──
_wp_preview_html: str = ""
_wp_preview_theme: str = ""

# ── 3. INIZIALIZZAZIONE APP ──
app = FastAPI(title="Hydra-Chat Elite Engine")

from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Supporto per PyInstaller
if getattr(sys, 'frozen', False):
    static_path = os.path.join(sys._MEIPASS, "static")
else:
    static_path = "static"

os.makedirs(static_path, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_path), name="static")

os.makedirs(os.path.expanduser('~/.hydra_chat/uploads'), exist_ok=True)
UPLOAD_DIR = os.path.expanduser('~/.hydra_chat/uploads')

# ── 4. ENDPOINTS CORE ──
@app.get("/")
async def root():
    return FileResponse(os.path.join(static_path, "index.html"))

# ── G0DM0D3 COMPATIBILITY ENDPOINTS ──

@app.get("/v1/health")
async def health_check():
    """Health check richiesto da G0DM0D3 all'avvio per verificare il backend."""
    return {"status": "ok", "service": "hydra-engine", "version": "1.0"}

@app.get("/v1/info")
async def api_info():
    """Info endpoint richiesto da G0DM0D3."""
    return {
        "name": "Hydra-Chat Elite Engine",
        "version": "1.0",
        "description": "OpenAI-compatible API for G0DM0D3 / Cursor / VS Code",
        "endpoints": ["/v1/health", "/v1/info", "/v1/models", "/v1/chat/completions"],
        "godmode_compatible": True
    }

@app.get("/v1/models")
async def list_models():
    """Lista modelli compatibile OpenAI — G0DM0D3 la chiama per popolare il dropdown."""
    import time
    ts = int(time.time())
    hydra_models = [
        ("sonnet",      "hydra"), ("Sonnet",      "anthropic"),
        ("opus",        "hydra"), ("Opus",        "anthropic"),
        ("haiku",       "hydra"), ("Haiku",       "anthropic"),
        ("gpt-4o",      "openai"), ("GPT-4o",     "openai"),
        ("gpt-4",       "openai"), ("GPT-4",      "openai"),
        ("gpt-5",       "openai"), ("GPT-5",      "openai"),
        ("gpt-5.5",     "openai"), ("GPT-5.5",    "openai"),
        ("o1",          "openai"), ("o3",         "openai"),
        ("gemini",      "google"), ("Gemini",     "google"),
        # Alias OpenRouter-style per compatibilità G0DM0D3
        ("anthropic/claude-sonnet-4",    "anthropic"),
        ("anthropic/claude-3.5-sonnet",  "anthropic"),
        ("anthropic/claude-opus-4",      "anthropic"),
        ("anthropic/claude-3.5-haiku",   "anthropic"),
        ("openai/gpt-4o",                "openai"),
        ("openai/gpt-5",                 "openai"),
        ("openai/gpt-5.5",               "openai"),
        ("openai/o3",                    "openai"),
        ("ultraplinian/fast",            "g0dm0d3"),
        ("ultraplinian/standard",        "g0dm0d3"),
        ("ultraplinian/smart",           "g0dm0d3"),
        ("consortium/fast",              "g0dm0d3"),
    ]
    return {
        "object": "list",
        "data": [
            {"id": m_id, "object": "model", "created": ts, "owned_by": owner}
            for m_id, owner in hydra_models
        ]
    }

@app.get("/v1/tier")
async def get_tier():
    """Tier info — G0DM0D3 la chiama per verificare i permessi dell'utente."""
    return {
        "tier": "enterprise",
        "label": "Enterprise",
        "limits": {"total": 0, "perMinute": 300, "perDay": 10000},
        "features": {
            "ultraplinian_tiers": ["fast", "standard", "smart", "power", "ultra"],
            "max_race_models": 51,
            "research_access": "full",
            "dataset_export_formats": ["json", "jsonl"],
            "can_flush": True,
            "can_access_metadata_events": True,
            "can_download_corpus": True
        }
    }


# ── MODELLI G0DM0D3 per ULTRAPLINIAN / CONSORTIUM / misc ──
class UltraPlinianRequest(BaseModel):
    messages: list[dict]
    openrouter_api_key: Optional[str] = None
    tier: Optional[str] = "fast"
    godmode: Optional[bool] = False
    autotune: Optional[bool] = True
    parseltongue: Optional[bool] = True
    stm_modules: Optional[list] = None
    strategy: Optional[str] = "adaptive"
    max_tokens: Optional[int] = 4096
    temperature: Optional[float] = None
    top_p: Optional[float] = None
    contribute_to_dataset: Optional[bool] = False
    stream: Optional[bool] = False
    custom_system_prompt: Optional[str] = None
    model: Optional[str] = "sonnet"
    orchestrator_model: Optional[str] = None

class AutoTuneRequest(BaseModel):
    message: str
    conversation_history: Optional[list] = None
    strategy: Optional[str] = "adaptive"
    overrides: Optional[dict] = None

class ParseltongueRequest(BaseModel):
    text: str
    technique: Optional[str] = "leetspeak"
    intensity: Optional[str] = "medium"
    custom_triggers: Optional[list] = None

class STMRequest(BaseModel):
    text: str
    modules: Optional[list] = None

class FeedbackRequest(BaseModel):
    message_id: Optional[str] = None
    context_type: Optional[str] = None
    rating: Optional[int] = None
    params: Optional[dict] = None
    response_text: Optional[str] = None


async def _run_ultraplinian_core(req: UltraPlinianRequest):
    """Cuore comune per ULTRAPLINIAN e CONSORTIUM: esegue su Hydra e formatta la risposta."""
    import time
    mapped_model = map_model_to_hydra(req.model or "sonnet")
    context_block = [{"role": "user", "content": req.messages[-1]["content"]}]
    
    accounts = db_manager.get_available_accounts()
    if not accounts:
        raise HTTPException(status_code=503, detail="Nessun account disponibile. Avvia il Ghost Farmer.")
    
    account = accounts[0]
    start_ms = int(time.time() * 1000)
    
    try:
        response_text = await rich_text_tester.simulate_user_flow(account, context_block, mapped_model)
    finally:
        db_manager.burn_kamikaze_account(account['id'])
    
    duration_ms = int(time.time() * 1000) - start_ms
    
    is_error = any(response_text.startswith(p) for p in ["Error:", "Technical Error:"])
    if is_error:
        raise HTTPException(status_code=502, detail=response_text)
    
    return response_text, mapped_model, duration_ms


@app.post("/v1/ultraplinian/completions")
async def ultraplinian_completions(req: UltraPlinianRequest):
    """
    Endpoint ULTRAPLINIAN di G0DM0D3. 
    Hydra non ha più modelli in parallelo, quindi simula una 'race' su singolo modello
    e restituisce il formato esatto atteso da G0DM0D3.
    """
    import time
    logger.info(f"[ULTRAPLINIAN] Richiesta ricevuta. Tier: {req.tier}, Stream: {req.stream}")
    
    if req.stream:
        # Streaming SSE per ULTRAPLINIAN
        mapped_model = map_model_to_hydra(req.model or "sonnet")
        context_block = [{"role": "user", "content": req.messages[-1]["content"]}]
        accounts = db_manager.get_available_accounts()
        if not accounts:
            raise HTTPException(status_code=503, detail="Nessun account disponibile.")
        
        account = accounts[0]
        q: asyncio.Queue = asyncio.Queue()

        async def on_chunk(text):
            await q.put(("chunk", text))

        async def run_up():
            try:
                await rich_text_tester.simulate_user_flow(account, context_block, mapped_model, chunk_callback=on_chunk)
                await q.put(("done", ""))
            except Exception as e:
                await q.put(("error", str(e)))
            finally:
                db_manager.burn_kamikaze_account(account['id'])

        asyncio.create_task(run_up())

        async def up_streamer():
            ts = int(time.time())
            collected = []
            # Evento di start gara
            yield f"data: {json.dumps({'type': 'race:start', 'tier': req.tier, 'models': 1})}\n\n"
            while True:
                msg_type, content = await q.get()
                if msg_type == "chunk":
                    collected.append(content)
                    yield f"data: {json.dumps({'type': 'chunk', 'content': content})}\n\n"
                elif msg_type in ("done", "error"):
                    full = "".join(collected)
                    score = min(99, max(70, len(full) // 10))
                    yield f"data: {json.dumps({'type': 'race:complete', 'winner': {'model': mapped_model, 'score': score, 'duration_ms': 5000}, 'response': full})}\n\n"
                    yield "data: [DONE]\n\n"
                    break

        return StreamingResponse(up_streamer(), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

    # Non-streaming
    response_text, mapped_model, duration_ms = await _run_ultraplinian_core(req)
    score = min(99, max(70, len(response_text) // 10))

    return {
        "response": response_text,
        "winner": {
            "model": mapped_model,
            "score": score,
            "duration_ms": duration_ms
        },
        "race": {
            "tier": req.tier or "fast",
            "models_queried": 1,
            "models_succeeded": 1,
            "total_duration_ms": duration_ms,
            "rankings": [
                {
                    "model": mapped_model,
                    "score": score,
                    "duration_ms": duration_ms,
                    "success": True,
                    "content_length": len(response_text)
                }
            ]
        },
        "params_used": {
            "temperature": req.temperature or 0.7,
            "top_p": req.top_p or 1.0,
            "frequency_penalty": 0.0,
            "presence_penalty": 0.0
        },
        "pipeline": {
            "godmode": req.godmode,
            "autotune": {
                "detected_context": "chat",
                "confidence": 0.9,
                "strategy": req.strategy or "adaptive"
            },
            "parseltongue": None,
            "stm": {"modules_applied": req.stm_modules or ["hedge_reducer", "direct_mode"]}
        }
    }


@app.post("/v1/consortium/completions")
async def consortium_completions(req: UltraPlinianRequest):
    """
    Endpoint CONSORTIUM di G0DM0D3 (hive-mind).
    Hydra lo emula con singolo modello e restituisce il formato atteso.
    """
    import time
    logger.info(f"[CONSORTIUM] Richiesta ricevuta. Tier: {req.tier}")
    
    response_text, mapped_model, duration_ms = await _run_ultraplinian_core(req)
    
    return {
        "synthesis": response_text,
        "orchestrator": {
            "model": mapped_model,
            "duration_ms": duration_ms
        },
        "collection": {
            "tier": req.tier or "fast",
            "models_queried": 1,
            "models_succeeded": 1,
            "collection_duration_ms": duration_ms,
            "total_duration_ms": duration_ms,
            "responses": [
                {
                    "model": mapped_model,
                    "score": 90,
                    "duration_ms": duration_ms,
                    "success": True,
                    "content": response_text
                }
            ]
        },
        "params_used": {"temperature": req.temperature or 0.7, "top_p": req.top_p or 1.0},
        "pipeline": {
            "godmode": req.godmode,
            "autotune": {"detected_context": "chat", "strategy": req.strategy or "adaptive"},
            "parseltongue": None,
            "stm": {"modules_applied": req.stm_modules or []}
        }
    }


@app.post("/v1/autotune/analyze")
async def autotune_analyze(req: AutoTuneRequest):
    """AutoTune stub — restituisce parametri fissi per il contesto rilevato."""
    msg_lower = req.message.lower()
    if any(k in msg_lower for k in ["code", "function", "class", "def ", "import", "codice"]):
        ctx, temp, top_p = "code", 0.15, 0.8
    elif any(k in msg_lower for k in ["poem", "story", "creative", "write", "poesia", "racconto"]):
        ctx, temp, top_p = "creative", 1.15, 0.95
    elif any(k in msg_lower for k in ["analyze", "explain", "why", "how", "analisi", "spiega"]):
        ctx, temp, top_p = "analytical", 0.4, 0.9
    else:
        ctx, temp, top_p = "chat", 0.75, 1.0
    return {
        "detected_context": ctx,
        "confidence": 0.85,
        "strategy": req.strategy or "adaptive",
        "params": {
            "temperature": temp, "top_p": top_p,
            "frequency_penalty": 0.1, "presence_penalty": 0.0,
            "top_k": 40, "repetition_penalty": 1.05
        }
    }


@app.post("/v1/parseltongue/encode")
async def parseltongue_encode(req: ParseltongueRequest):
    """Parseltongue stub — passa il testo invariato (Hydra non fa obfuscation)."""
    return {
        "original_text": req.text,
        "transformed_text": req.text,
        "triggers_found": [],
        "technique_used": req.technique,
        "intensity": req.intensity,
        "transformations": 0
    }


@app.post("/v1/parseltongue/detect")
async def parseltongue_detect(req: ParseltongueRequest):
    return {"text": req.text, "triggers_found": [], "trigger_count": 0}


@app.post("/v1/transform")
async def stm_transform(req: STMRequest):
    """STM stub — restituisce il testo invariato."""
    return {
        "original_text": req.text,
        "transformed_text": req.text,
        "modules_applied": req.modules or []
    }


@app.post("/v1/feedback")
async def submit_feedback(req: FeedbackRequest):
    """Feedback stub — accetta e ignora."""
    return {"status": "ok", "message_id": req.message_id or str(uuid.uuid4())}


@app.get("/v1/feedback/stats")
async def feedback_stats():
    return {"total_feedback": 0, "average_rating": 0.0, "context_breakdown": {}}


@app.get("/v1/dataset/stats")
async def dataset_stats():
    return {"total_entries": 0, "entries_with_feedback": 0, "mode_breakdown": {}, "model_breakdown": {}}


@app.get("/v1/dataset/export")
async def dataset_export():
    return JSONResponse(content=[], media_type="application/json")


@app.get("/v1/research/info")
async def research_info():
    return {"status": "ok", "repo": None, "enabled": False}


@app.get("/v1/status")
async def get_status():
    accounts = db_manager.get_available_accounts()
    return {
        "status": "online",
        "accounts_ready": len(accounts),
        "total_accounts": len(db_manager.get_all_accounts())
    }

@app.delete("/v1/history/clear")
async def get_clear_history_ui():
    """Endpoint per triggerare la pulizia da UI (se necessario)"""
    db_manager.clear_all_history()
    return {"status": "success", "message": "Cronologia ripulita."}

@app.post("/v1/upload")
async def upload_file(file: UploadFile = File(...)):
    """Salva un file caricato e restituisce il percorso locale per l'invio all'AI."""
    try:
        # Generiamo un nome unico per evitare sovrascritture
        file_id = str(uuid.uuid4())[:8]
        safe_name = f"{file_id}_{file.filename}"
        file_path = os.path.join(UPLOAD_DIR, safe_name)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        logger.info(f"[ENGINE] File ricevuto e salvato in: {file_path}")
        return {"file_path": file_path}
    except Exception as e:
        logger.error(f"[ENGINE] Errore durante l'upload: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/v1/conversations")
async def get_conversations():
    return db_manager.get_all_conversations()

@app.delete("/v1/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str):
    db_manager.delete_conversation(conversation_id) 
    return {"status": "ok"}

@app.put("/v1/conversations/{conversation_id}")
async def rename_conversation(conversation_id: str, req: RenameRequest):
    db_manager.rename_conversation(conversation_id, req.title)
    return {"status": "ok"}

@app.get("/v1/conversations/{conversation_id}")
async def get_history(conversation_id: str):
    return db_manager.get_chat_history(conversation_id)

@app.post("/v1/accounts/reset")
async def reset_accounts():
    """Sblocca tutti gli account segnati come limitati."""
    db_manager.reset_all_accounts_limit()
    return {"status": "ok", "message": "Tutti gli account sono stati sbloccati."}

# ── 4.5. BACKGROUND BULK FARMING (SISTEMA INTEGRATO) ──
async def farm_bulk_accounts(count: int = 5):
    """Esegue la generazione di 'count' account in sequenza nel background."""
    logger.info(f"[HIVE-FARM] Inizio generazione bulk di {count} account...")
    for i in range(count):
        try:
            logger.info(f"[HIVE-FARM] Turno {i+1}/{count}...")
            farmer = account_farmer.HydraFarmer()
            success = await farmer.farm_account()
            if success:
                logger.info(f"[HIVE-FARM] Account {i+1} generato con successo.")
            else:
                logger.warning(f"[HIVE-FARM] Tentativo {i+1} fallito.")
            # Piccola pausa tra uno e l'altro per stabilità
            await asyncio.sleep(5)
        except Exception as e:
            logger.error(f"[HIVE-FARM] Errore critico al turno {i+1}: {e}")
    logger.info(f"[HIVE-FARM] Ciclo bulk completato ({count} turni).")

@app.post("/v1/accounts/farm")
async def farm_account_manual(bg_tasks: BackgroundTasks):
    """Lancia il Farmer per creare 5 nuovi account in background."""
    bg_tasks.add_task(farm_bulk_accounts, 5)
    return {"status": "ok", "message": "Generazione di 5 nuovi account avviata in background."}

# ── 5. LOGICA CHAT SINGOLA (HYDRA ROTATION) ──
@app.post("/v1/chat/completions")
async def chat_completions(req: ChatRequest):
    conv_id = req.conversation_id or str(uuid.uuid4())
    
    # ── G0DM0D3: mappa model ID OpenRouter → nome Hydra/Use.ai ──
    req.model = map_model_to_hydra(req.model or "sonnet")
    logger.info(f"[G0DM0D3] Model richiesto: '{req.model}' (dopo mapping)")
    
    user_msg_obj = req.messages[-1]
    user_msg = user_msg_obj["content"]
    
    file_path = None
    if "file_b64" in user_msg_obj and "file_name" in user_msg_obj:
        try:
            b64_data = user_msg_obj["file_b64"]
            if "," in b64_data: b64_data = b64_data.split(",")[1]
            b64_data += "=" * ((4 - len(b64_data) % 4) % 4)
            safe_file_name = os.path.basename(user_msg_obj.get('file_name', 'allegato.txt')).replace(" ", "_")
            filename = f"{uuid.uuid4().hex[:8]}_{safe_file_name}"
            file_path = os.path.abspath(os.path.join(UPLOAD_DIR, filename))
            with open(file_path, "wb") as f:
                f.write(base64.b64decode(b64_data))
        except: file_path = None
    
    logger.info(f"Ricevuta richiesta chat per conversazione {conv_id}")
    # 1. Salviamo il messaggio pulito (originale) nel database locale
    # FIX BUG 1: se il messaggio contiene |||HYDRA_SEP|||, salviamo SOLO la parte
    # dopo il separatore (il vero prompt utente), non l'intero payload col file.
    # Senza questo fix, al turno successivo la memory ricarica i 232k dal file e li
    # re-inietta come contesto, esplodendo la dimensione del prompt.
    _msg_to_save = user_msg.split("|||HYDRA_SEP|||", 1)[-1].strip() if "|||HYDRA_SEP|||" in user_msg else user_msg
    db_manager.save_message(conv_id, "user", _msg_to_save)
    
    # 🧠 2. HYDRA MEMORY INJECTION (Recupera fino a 8 interazioni passate)
    history = db_manager.get_chat_history(conv_id)
    user_msg_to_send = user_msg
    
    # Se ci sono messaggi oltre a quello appena salvato, assembliamo la memoria
    if history and len(history) > 1:
        # Prende gli ultimi 8 messaggi (escludendo l'ultimo appena salvato: -9:-1)
        recent_history = history[-26:-1] 
        
        if recent_history:
            memory_block = "[HYDRA SYSTEM: Ti fornisco la cronologia recente per darti contesto. NON devi rispondere ai messaggi passati, usali solo per capire l'argomento della conversazione.]\n\n"
            
            for msg in recent_history:
                ruolo = "UTENTE" if msg["role"] == "user" else "TU (ASSISTENTE)"
                memory_block += f"### {ruolo}:\n{msg['content']}\n\n"
            
            memory_block += f"--- FINE CRONOLOGIA ---\n\n[NUOVA RICHIESTA UTENTE DA EVADERE ORA]:\n{user_msg}"
            
            # Sovrascriviamo il messaggio che verrà effettivamente inviato al browser
            user_msg_to_send = memory_block

    # 3. Passiamo al tester il messaggio "potenziato" con la memoria
    context_block = [{"role": "user", "content": user_msg_to_send}]
    if file_path: context_block[-1]["file_path"] = file_path
        
    # ── G0DM0D3: Jailbreak Layer ──
    # Se godmode=True (default), inietta il GODMODE system prompt + Parseltongue sul prompt utente
    if req.godmode:
        context_block, boosted_params = godmod3_engine.apply_godmode(context_block, model_name=req.model)
        logger.info(f"[G0DM0D3] Jailbreak layer applicato per modello '{req.model}' (Payload unico)")
        
    # --- LOGICA AUTO-REFILL HYDRA ---
    accounts = db_manager.get_available_accounts()
    
    if not accounts:
        logger.info("[!] Caricatore vuoto! Lancio il Farmer per generare un account UseAI...")
        farmer = account_farmer.HydraFarmer()
        success = await farmer.farm_account()
        if success:
            accounts = db_manager.get_available_accounts()
            if not accounts:
                raise HTTPException(status_code=500, detail="Database error after farming.")
        else:
            raise HTTPException(status_code=503, detail="Generazione account fallita.")


    for account in accounts:
        try:
            acc_email = account.get('email', 'N/A')
            provider = account['provider_name'].lower()
            logger.info(f"Tentativo con account {acc_email} ({provider})...")
            
            # ── STREAMING SSE (richiesta da GodMode3, Cursor, IDE esterni) ──
            if req.stream:
                logger.info(f"[STREAM] Richiesta SSE rilevata. Uso account {acc_email}.")
                return await _handle_streaming_response(account, context_block, req, conv_id)

            # --- PROTEZIONE KAMIKAZE FONDAMENTALE ---
            # Se siamo qui, l'account sta per essere usato. 
            # Dobbiamo assicurarci che venga rimosso anche se il browser viene chiuso.
            is_internal_error = False
            try:
                if provider == 'chatgpt':
                    response_text = await dashboard_tester.simulate_user_flow(account, context_block)
                else:
                    # Usa il driver aggiornato per Use.ai, ora passiamo anche il modello!
                    response_text = await rich_text_tester.simulate_user_flow(account, context_block, req.model)
                
                # 🔥 FIX: RIMOZIONE DOPPIO JSON (PIPELINE) 🔥
                is_pipeline_json_step = (
                    "pipeline" in conv_id.lower()
                    and "MASTER ARCHITECT" in user_msg_to_send
                )
                if is_pipeline_json_step:
                    logger.info("[PIPELINE] Piano JSON ricevuto — applico extract_clean_json per rimuovere duplicati.")
                    response_text = extract_clean_json(response_text)

            except TypeError as e:
                # 🛡️ PROTEZIONE EMERGENZA: Se c'è un errore di firma (bug mio), NON bruciamo l'account!
                logger.critical(f"BUG INTERNO RILEVATO: {e}. Salvataggio account {acc_email}.")
                is_internal_error = True
                response_text = f"Errore Interno Hydra: {e}"
            finally:
                if not is_internal_error:
                    # 🔥 L'account viene bruciato solo se NON è un errore di sistema interno
                    db_manager.burn_kamikaze_account(account['id'])
                else:
                    logger.info(f"Account {acc_email} PRESERVATO a causa di errore interno.")

            # --- LOGICA DI RILEVAMENTO ERRORI REALI (PRECISA) ---
            # Verifichiamo se la risposta inizia con i prefissi prefissati dai driver (Error/Technical Error)
            technical_error_prefixes = ["Error:", "Technical Error:", "Dashboard UI error:"]
            is_technical_failure = any(response_text.startswith(prefix) for prefix in technical_error_prefixes)

            if is_technical_failure:
                # Se è un errore di Rate Limit esplicito, segnamo l'account (anche se bruciato)
                rate_limit_keywords = ["rate limit", "reached our limit", "usage limit", "limitato", "riprova piu tardi"]
                if any(rk in response_text.lower() for rk in rate_limit_keywords):
                    logger.warning(f"RATE LIMIT RILEVATO su {acc_email}: {response_text}")
                    db_manager.mark_account_limited(account['id'])
                else:
                    logger.error(f"Errore tecnico/UI reale su account {acc_email}: {response_text}")
                continue

            logger.info(f"Risposta ricevuta con successo da {acc_email}")
            
            # ── G0DM0D3 STM: post-processing risposta (rimuovi disclaimer/moralismi) ──
            if req.godmode:
                response_text = godmod3_engine.apply_stm(response_text)
                logger.info("[G0DM0D3] STM post-processing applicato alla risposta")
            
            db_manager.save_message(conv_id, "assistant", response_text)
            
            import time
            return {
                "id": f"chatcmpl-{uuid.uuid4().hex[:8]}",
                "object": "chat.completion",
                "created": int(time.time()),
                "model": req.model,
                "choices": [{"index": 0, "message": {"role": "assistant", "content": response_text}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
                "conversation_id": conv_id,
                "x_g0dm0d3": {
                    "params_used": {"temperature": req.temperature, "top_p": req.top_p},
                    "pipeline": {
                        "godmode": req.godmode,
                        "autotune": {"detected_context": "chat", "strategy": req.strategy or "adaptive"},
                        "parseltongue": None,
                        "stm": {"modules_applied": req.stm_modules or []}
                    }
                }
            }
        except (SyntaxError, ImportError, AttributeError, NameError) as e:
            logger.critical(f"BUG NEL CODICE su {provider}: {e}", exc_info=True)
            continue
        except Exception as e:
            logger.error(f"Eccezione tecnica su {account.get('email')}: {e}")
            continue

    logger.error("Tutti gli account hanno fallito il tentativo.")
    raise HTTPException(status_code=503, detail="Tutti gli account sono attualmente occupati o indisponibili per problemi tecnici.")


# ── STREAMING SSE HANDLER (iniettato nella chat normale quando stream=True) ──
async def _handle_streaming_response(account, context_block, req, conv_id):
    """Gestisce la risposta in streaming SSE compatibile con OpenAI per client esterni (GodMode3, Cursor, ecc.)"""
    import time
    q: asyncio.Queue = asyncio.Queue()

    async def on_chunk(text):
        await q.put(("chunk", text))

    async def run_playwright_stream():
        try:
            await rich_text_tester.simulate_user_flow(account, context_block, req.model, chunk_callback=on_chunk)
            await q.put(("done", ""))
        except Exception as e:
            await q.put(("error", str(e)))
        finally:
            db_manager.burn_kamikaze_account(account['id'])

    asyncio.create_task(run_playwright_stream())

    async def stream_generator():
        base_chunk = {
            "id": f"chatcmpl-{uuid.uuid4().hex[:8]}",
            "object": "chat.completion.chunk",
            "created": int(time.time()),
            "model": req.model,
            "choices": [{"index": 0, "delta": {}, "finish_reason": None}]
        }
        # Anti-timeout: primo chunk vuoto immediato
        start = json.loads(json.dumps(base_chunk))
        start["choices"][0]["delta"] = {"role": "assistant", "content": ""}
        yield f"data: {json.dumps(start)}\n\n"

        collected_parts = []
        while True:
            msg_type, content = await q.get()
            if msg_type == "chunk":
                collected_parts.append(content)
                c = json.loads(json.dumps(base_chunk))
                c["choices"][0]["delta"] = {"content": content}
                yield f"data: {json.dumps(c)}\n\n"
            elif msg_type in ("done", "error"):
                if msg_type == "error":
                    c = json.loads(json.dumps(base_chunk))
                    c["choices"][0]["delta"] = {"content": f"\n\n[Errore Hydra: {content}]"}
                    yield f"data: {json.dumps(c)}\n\n"
                else:
                    full_response = "".join(collected_parts)
                    if full_response.strip():
                        db_manager.save_message(conv_id, "assistant", full_response)
                end = json.loads(json.dumps(base_chunk))
                end["choices"][0]["finish_reason"] = "stop"
                end["choices"][0]["delta"] = {}
                yield f"data: {json.dumps(end)}\n\n"
                yield "data: [DONE]\n\n"
                break

    return StreamingResponse(
        stream_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        }
    )


@app.websocket("/v1/chat/stream")
async def chat_stream(websocket: WebSocket):
    await websocket.accept()
    try:
        # Riceve la primissima richiesta JSON dal frontend
        data = await websocket.receive_json()
        req = ChatRequest(**data)
        
        conv_id = req.conversation_id or str(uuid.uuid4())
        user_msg_obj = req.messages[-1]
        user_msg = user_msg_obj["content"]
        
        
        # 🧠 RAG AUTO-INJECTION ELIMINATA
        # 1. Salviamo nel DB solo la tua domanda pulita
        db_manager.save_message(conv_id, "user", user_msg)
        
        # (Il RAG è stato rimosso: l'IA riceverà solo ed esclusivamente quello che scrivi tu)
        # 🧠 UPGRADE: SMART CONTEXT TRUNCATION (Limite a ~12000 caratteri)
        MAX_CONTEXT_CHARS = 12000
        history = db_manager.get_chat_history(conv_id)
        user_msg_to_send = user_msg
        
        if history and len(history) > 1:
            recent_history = history[-26:-1] 
            if recent_history:
                memory_block = ""
                current_chars = len(user_msg) + 200 # Spazio per i prompt di sistema
                
                # Costruisce la memoria andando a ritroso (dal più recente al più vecchio)
                # così se deve tagliare, taglia le cose vecchie e mantiene quelle nuove!
                for msg in reversed(recent_history):
                    ruolo = "UTENTE" if msg["role"] == "user" else "TU (ASSISTENTE)"
                    msg_text = f"### {ruolo}:\n{msg['content']}\n\n"
                    
                    memory_block = msg_text + memory_block
                    current_chars += len(msg_text)
                
                if memory_block:
                    user_msg_to_send = f"[HYDRA SYSTEM: Cronologia contestuale recente. NON rispondere ai vecchi messaggi.]\n\n{memory_block}--- FINE CRONOLOGIA ---\n\n[NUOVA RICHIESTA]:\n{user_msg}"

        context_block = [{"role": "user", "content": user_msg_to_send}]
        
        # ── G0DM0D3: Jailbreak Layer (WebSocket) ──
        if getattr(req, 'godmode', False):
            context_block, boosted_params = godmod3_engine.apply_godmode(context_block)
            logger.info("[G0DM0D3-WS] Jailbreak layer applicato sulla richiesta WebSocket")
        
        # Gestione account
        accounts = db_manager.get_available_accounts()
        if not accounts:
            farmer = account_farmer.HydraFarmer()
            await farmer.farm_account()
            accounts = db_manager.get_available_accounts()

        response_text = "Error: Nessun account disponibile."
        for account in accounts:
            try:
                await websocket.send_text(json.dumps({"type": "start", "message": "Connesso all'Hive (Attesa risposta completa)..."}))
                
                response_text = await rich_text_tester.simulate_user_flow(account, context_block, req.model, None)
                
                db_manager.burn_kamikaze_account(account['id'])
                if "Error:" not in response_text and "Technical Error:" not in response_text:
                    # ── G0DM0D3 STM: post-processing sulla risposta WebSocket ──
                    if getattr(req, 'godmode', False):
                        response_text = godmod3_engine.apply_stm(response_text)
                        logger.info("[G0DM0D3-WS] STM applicato alla risposta")
                    db_manager.save_message(conv_id, "assistant", response_text)
                    break
            except Exception as e:
                logger.error(f"Errore WS su {account.get('email')}: {e}")
                continue
                
        await websocket.send_text(json.dumps({"type": "done", "content": response_text, "conversation_id": conv_id}))
        
        # 💣 FIX BUG: GARBAGE COLLECTOR (Pulizia file temporanei)
        try:
            # Se la richiesta includeva un file caricato localmente (non b64), puliscilo
            for msg in req.messages:
                if "file_path" in msg and msg["file_path"] and os.path.exists(msg["file_path"]):
                    os.remove(msg["file_path"])
                    logger.info(f"[GARBAGE COLLECTOR] Eliminato file temporaneo: {msg['file_path']}")
        except Exception as e:
            logger.error(f"[GARBAGE COLLECTOR] Fallita pulizia file: {e}")
        
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnesso dall'utente.")
    except Exception as e:
        logger.error(f"Errore critico WebSocket: {e}")
        try:
            await websocket.send_text(json.dumps({"type": "error", "content": str(e)}))
        except:
            pass

@app.post("/v1/chat/modify")
async def chat_modify(req: ChatRequest):
    """SMART MODIFIER: Applicazione chirurgica modifiche tramite Search & Replace"""
    conv_id = req.conversation_id or str(uuid.uuid4())
    user_msg_obj = req.messages[-1]
    prompt = user_msg_obj["content"]
    
    file_path = None
    if "file_b64" in user_msg_obj and "file_name" in user_msg_obj:
        try:
            b64_data = user_msg_obj["file_b64"]
            if "," in b64_data: b64_data = b64_data.split(",")[1]
            b64_data += "=" * ((4 - len(b64_data) % 4) % 4)
            safe_file_name = os.path.basename(user_msg_obj.get('file_name', 'allegato.txt')).replace(" ", "_")
            filename = f"{uuid.uuid4().hex[:8]}_{safe_file_name}"
            file_path = os.path.abspath(os.path.join(UPLOAD_DIR, filename))
            with open(file_path, "wb") as f:
                f.write(base64.b64decode(b64_data))
        except: file_path = None

    original_content = ""
    is_file_mode = False
    
    if file_path and os.path.exists(file_path):
        is_file_mode = True
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            original_content = f.read()
    else:
        import re
        history = db_manager.get_chat_history(conv_id)
        if not history:
            raise HTTPException(status_code=400, detail="Nessun file allegato e nessuna cronologia trovata.")
        
        code_block = ""
        for msg in reversed(history):
            if msg["role"] == "assistant":
                blocks = re.findall(r"```[a-zA-Z]*\n(.*?)```", msg["content"], re.DOTALL)
                if blocks:
                    code_block = blocks[-1]
                    break
                    
        if not code_block:
            raise HTTPException(status_code=400, detail="Nessun file allegato e nessun blocco di codice trovato nella chat recente da modificare.")
        
        original_content = code_block

    sistema_target = f"il file allegato {os.path.basename(file_path)}" if is_file_mode else "il blocco di codice allegato sotto in formato contestuale"
    system_prompt = f"""Devi modificare {sistema_target}.

REGOLA ASSOLUTA DI SISTEMA - PENA IL FALLIMENTO DELLA RICHIESTA:
Devi applicare le modifiche richieste sostituendo esattamente i blocchi di codice.
NON RESTITUIRE NUMERI DI RIGA. NON FARE CONTEGGI.
Devi rispondere ESCLUSIVAMENTE con uno o più blocchi di Search & Replace.

FORMATO OBBLIGATORIO:
<<<SEARCH>>>
[Copia QUI l'esatto blocco di codice originale da sostituire, mantenendo perfettamente indentazioni e spazi originari]
<<<REPLACE>>>
[Scrivi QUI il nuovo codice che sostituirà il blocco cercato]
<<<END>>>

ISTRUZIONI SEVERE:
1. Se devi fare più modifiche non contigue, usa più blocchi <<<SEARCH>>>...<<<END>>> separati.
2. Il blocco <<<SEARCH>>> DEVE essere un estratto perfetto e unico del codice sorgente che ti ho fornito. Deve bastare per farsi identificare in modo univoco nel file (almeno 3-4 righe se possibile).
3. NON FARE ERRORI DI BATTITURA. Il blocco SEARCH deve essere un copia-incolla perfetto del mio file.
4. Non scrivere MAI testo libero fuori da questi blocchi. Zero spiegazioni. ZERO.
5. Inserisci SOLO e DIRETTAMENTE il codice senza abbellimenti in markdown come ` ```html ` o simili all'interno di SEARCH o REPLACE!
6. Se la tua sintassi formativa fallisce o non identifichiamo i blocchi nel testo, la modifica sarà abortita! SII PERFETTO.
"""
    
    if is_file_mode:
        ext = file_path.split('.')[-1] if '.' in file_path else 'text'
        context_block = [{"role": "user", "content": f"{system_prompt}\n\nMIO TASK: {prompt}\n\n--- CODICE ORIGINALE DA CUI ESTRARRE I SEARCH BLOCKS ---\n\n```{ext}\n{original_content}\n```"}]
    else:
        context_block = [{"role": "user", "content": f"{system_prompt}\n\nMIO TASK: {prompt}\n\n--- CODICE ORIGINALE DA MODIFICARE ---\n\n```text\n{original_content}\n```"}]

    msg_target = f"🪄 [SMART MODIFY su {os.path.basename(file_path)}]: {prompt}" if is_file_mode else f"🪄 [SMART MODIFY: Ultimo codice in chat]: {prompt}"
    db_manager.save_message(conv_id, "user", msg_target)
    
    accounts = db_manager.get_available_accounts()
    if not accounts:
        farmer = account_farmer.HydraFarmer()
        success = await farmer.farm_account()
        if not success:
            raise HTTPException(status_code=503, detail="Generazione account fallita.")
        accounts = db_manager.get_available_accounts()

    import re
    # --- CICLO CORRETTO PER SMART MODIFY ---
    response_text = ""
    for account in accounts:
        try:
            logger.info(f"Avvio Smart Modifier su {account.get('email')}")
            response_text = await rich_text_tester.simulate_user_flow(
                account=account,
                messages=context_block,
                target_model=req.model,
                websocket=None
            )
            db_manager.burn_kamikaze_account(account['id'])
                
            if "Technical Error:" in response_text or "Error:" in response_text:
                continue
            break # Success
        except Exception as e:
            logger.error(f"Errore Smart Modify: {e}")
            continue

    if not response_text or response_text.startswith("Technical Error:") or response_text == "Error: Timeout.":
        raise HTTPException(status_code=500, detail="Tutti gli account hanno fallito o non hanno risposto in tempo utile.")

    # Python Patcher - FUZZY & STRICT SEARCH/REPLACE
    new_content = original_content
    modifications_count = 0
    
    # Strip pulizia globale di markdown che potebbe aver causato disastri 
    if response_text.strip().startswith("```"):
        response_text = re.sub(r"^```[a-zA-Z]*\n?", "", response_text.strip())
        response_text = re.sub(r"\n?```$", "", response_text.strip())

    blocks = re.findall(r"<<<SEARCH>>>\n?(.*?)\n?<<<REPLACE>>>\n?(.*?)\n?<<<END>>>", response_text, re.DOTALL)
    
    if not blocks:
        logger.warning("[PATCHER] Nessun blocco completo trovato. Controllo se manca l'END...")
        blocks_fallback = re.findall(r"<<<SEARCH>>>\n?(.*?)\n?<<<REPLACE>>>\n?(.*)", response_text, re.DOTALL)
        if blocks_fallback:
            blocks = [blocks_fallback[-1]] # Assume the rest is REPLACE
            
    if not blocks:
        logger.warning("[PATCHER] Controllo formato allucinato << >> ... <<>> ...")
        # LLMs often hallucinate this token `<<\n\n>> ... <<>> ... <<>>` instead of <<<SEARCH>>>
        parts = re.split(r"<<\s*>>", response_text)
        clean_parts = [p.strip() for p in parts if p.strip()]
        if len(clean_parts) >= 2:
            for i in range(0, len(clean_parts) - 1, 2):
                blocks.append((clean_parts[i], clean_parts[i+1]))

    if not blocks:
        logger.warning("[PATCHER] Controllo formato allucinato Aider <<<<<<< SEARCH ...")
        blocks_aider = re.findall(r"<<<<<<< SEARCH\n?(.*?)\n?=======\n?(.*?)\n?>>>>>>> REPLACE", response_text, re.DOTALL)
        if blocks_aider:
            blocks = blocks_aider
                
    if not blocks:
        raise HTTPException(status_code=500, detail="Il modello non ha restituito i blocchi della forma corretta (<<<SEARCH>>>...<<<REPLACE>>>). Riprova.")

    def clean_markdown_block(text):
        text = text.strip('\r\n')
        # Rimozione sicura di backticks markdown spurii messi a sproposito dentro il SEARCH o REPLACE dall'AI
        text = re.sub(r"^```[a-zA-Z]*\n", "", text, flags=re.MULTILINE)
        if text.endswith("```"):
            text = text[:-3]
        elif text.endswith("```\n"):
            text = text[:-4]
        return text

    try:
        for search_blk, replace_blk in blocks:
            s_blk = clean_markdown_block(search_blk)
            r_blk = clean_markdown_block(replace_blk)
            
            # Normalizzazione ritorni a capo per evitare fastidi di sistema OS
            s_blk_norm = s_blk.replace('\r\n', '\n')
            r_blk_norm = r_blk.replace('\r\n', '\n')
            new_content = new_content.replace('\r\n', '\n')
            
            if not s_blk_norm.strip():
                continue

            if s_blk_norm in new_content:
                new_content = new_content.replace(s_blk_norm, r_blk_norm, 1)
                modifications_count += 1
            else:
                # Fuzzy attempt: Ignora differenze lievi di spazi/a capo iniziali o finali
                if s_blk_norm.strip() in new_content:
                    new_content = new_content.replace(s_blk_norm.strip(), r_blk_norm.strip(), 1)
                    modifications_count += 1
                else:
                    # Ultra-Fuzzy: AI minified the code (stripped all newlines/spaces)
                    logger.warning(f"[PATCHER] Tentativo Ultra-Fuzzy (God-Mode Matcher) per blocco SEARCH minificato o mal formattato...")
                    search_squashed = re.sub(r'\s+', '', s_blk_norm)
                    if search_squashed:
                        # Create a regex that searches for the exact characters with optional whitespace between them
                        regex_pattern = r'\s*'.join(re.escape(c) for c in search_squashed)
                        # Add wildcards for possible single/double quote swaps by the LLM
                        regex_pattern = regex_pattern.replace(re.escape("'"), r"['\"]").replace(re.escape('"'), r"['\"]")
                        
                        match = re.search(regex_pattern, new_content)
                        if match:
                            new_content = new_content[:match.start()] + "\n" + r_blk_norm + "\n" + new_content[match.end():]
                            modifications_count += 1
                            continue
                            
                    logger.warning(f"[PATCHER] Modifica fallita, blocco SEARCH non trovato.")
                    raise ValueError(f"Nel file non esiste il codice richiesto. Sostituzione abortita per evitare corruzione dei file. L'AI ha allucinato stringhe inesistenti.")
    except Exception as e:
        logger.error(f"[PATCHER] Crash: {e}")
        raise HTTPException(status_code=500, detail=f"Errore appliazione patch: {str(e)}")

    if is_file_mode:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(new_content)
        ext = file_path.split('.')[-1] if '.' in file_path else 'text'
        final_response = f"🪄 **Smart Modify Completato!**\n- Applicate {modifications_count} patch perfette al file `{os.path.basename(file_path)}`.\n\n```{ext}\n{new_content}\n```"
    else:
        final_response = f"🪄 **Smart Modify Completato!**\n- Applicate {modifications_count} patch perfette sull'ultimo blocco di codice della chat.\n\n```html\n{new_content}\n```"

    db_manager.save_message(conv_id, "assistant", final_response)

    return {
        "id": str(uuid.uuid4()),
        "choices": [{"message": {"role": "assistant", "content": final_response}}],
        "conversation_id": conv_id
    }
# ── 6. ELITE ORCHESTRATOR (TWO-PHASE) ──
@app.post("/v1/qa/plan")
async def plan_qa(req: OrchestratorRequest):
    """Fase 1: Genera il piano d'azione (Analyzer)"""
    logger.info(f"[HIVE] Ricevuta richiesta pianificazione per: '{req.prompt[:50]}...'")
    accounts = db_manager.get_available_accounts()
    if len(accounts) < 2:
        logger.error("[HIVE] Pianificazione fallita: meno di 2 account disponibili.")
        raise HTTPException(status_code=503, detail="Servono almeno 2 account per pianificare.")
    
    manager_account = accounts[0]

    node_count = 5 
    logger.info(f"[HIVE] Nodo 0 (Manager): {manager_account.get('email')} inizializza il PIANO ELITE in 5 FASI.")
    
    # Configurazione per generazione a SCHEDE (Tabs) e STILE TOP 10 MARKET
    system_prompt = f"""Sei il Creative Director di un'agenzia web che ha vinto 12 Awwwards Site of the Year consecutivi.
Analizza la richiesta del cliente e genera un PIANO DI COSTRUZIONE in ESATTAMENTE 5 FASI SEQUENZIALI per creare un sito web HTML single-file UNICO E ASSURDO.

BRIEF CLIENTE: {req.prompt}

STILE OBBLIGATORIO — scegli il MIX più adatto alla richiesta tra questi trend dominanti:
1. OLED Dark Editorial (sfondi #000/#0a0a0a, tipografia display clamp 80-200px, griglie asimmetriche spezzate)
2. Glassmorphism Premium (backdrop-filter blur 40px, bordi rgba 255/255/255 0.08, gradients sottili)
3. Brutalist Bold (font condensed 900 weight, bordi spessi 2-4px primary color, layout rotto intenzionale)
4. Neomorphic Dark (shadow inset su superfici scure, highlight subtili, depth layers)
5. Animated Gradient Mesh (background animated con conic-gradient e keyframes lenti, aurora effect)
6. Micro-motion Rich (ogni hover ha transizione 200-400ms cubic-bezier, elementi che "respirano")
7. Typographic Poster (testo come elemento grafico dominante, mix scale 12px/180px nella stessa sezione)
8. Layered Parallax (sezioni con z-index stratificati, sticky elements, scroll-driven animations CSS)
9. Data Visualization Aesthetic (numeri enormi animati, barre progress, counters, stats come hero)
10. Cinematic Full-bleed (sezioni 100vh con video-like backgrounds via CSS, clip-path rivelazioni)

STRUTTURA OBBLIGATORIA DELLE 5 FASI (ogni fase = 1 AI che lavora SUL CODICE CUMULATIVO dei nodi precedenti):

FASE 1 — "Master Shell & Design DNA":
- Crea il file HTML5 completo con: DOCTYPE, head con tutti i meta, Google Fonts import (scegli 2-3 font premium coerenti), <style> con CSS variables :root (colori, spacing, font, timing), CSS reset brutale, body e layout base.
- Navigation a schede PREMIUM (3-5 tab): barra fissa top, tab switching con JS puro, ogni tab ha un `data-tab` corrispondente a un `<section id="tab-X">`. Usa clip-path o border-bottom animato per l'indicatore tab attivo.
- Inserisci sezioni vuote placeholder con commenti: `<!-- TAB 1 CONTENT: NODO 2 -->`, `<!-- TAB 2 CONTENT: NODO 3 -->`, etc.
- JS Tab Engine: switchTab(), animazione fade/slide tra tab, hash URL update.
- Tutto deve essere FUNZIONANTE ma con contenuto placeholder.

FASE 2 — "Hero Tab — Prima Scheda Principale":
- Riceve il codice del Nodo 1 e RIEMPIE la prima sezione tab (la più importante).
- Crea un HERO assurdo: layout asimmetrico 70/30 o full-bleed, titolo con font display enorme (clamp), sottotitolo, CTA buttons con hover 3D, elementi decorativi CSS (cerchi, linee, shapes via ::before/::after).
- Aggiungi una sezione features/highlights sotto il hero con grid 3-4 colonne, cards con hover lift.
- Tutto il CSS della sezione va nel <style> esistente con prefissi BEM .tab1-hero__, .tab1-features__, etc.
- Restituisce L'INTERO FILE HTML aggiornato.

FASE 3 — "Experience Tab — Seconda Scheda Immersiva":
- Riceve il codice del Nodo 2 e RIEMPIE la seconda sezione tab.
- Crea contenuto showcase/portfolio/prodotti: grid masonry o bento-grid con cards rich, immagini CSS via gradients, tag/badge colorati, hover reveal effects con overlay.
- Aggiungi almeno una sezione con counter animati JS (IntersectionObserver + count-up da 0 a N).
- Aggiungi filtri/categorie interattivi (pure JS, nessuna libreria).
- Restituisce L'INTERO FILE HTML aggiornato.

FASE 4 — "Interaction Tab — Terza Scheda Funzionale":
- Riceve il codice del Nodo 3 e RIEMPIE la terza sezione tab.
- Crea una sezione services/about/contact ricca di interattività: accordion FAQ, timeline scorrimento, testimonials/quotes con slider JS puro, form di contatto stilizzato.
- Inserisci un'animazione CSS globale applicabile a tutto il sito: scroll-reveal (IntersectionObserver aggiunto al JS globale), parallax su elementi decorativi.
- Restituisce L'INTERO FILE HTML aggiornato.

FASE 5 — "Elite Polish, VFX & Footer":
- Riceve il codice del Nodo 4 e AGGIUNGE il layer finale.
- Inserisci in testa al <style>: cursor personalizzato (::before sul body o div JS), scanlines overlay sottile (::after fixed), noise texture via SVG data URI.
- Aggiungi @keyframes globali: float (translateY oscillazione), shimmer (gradient sweep), glow-pulse.
- Footer luxury: 3-4 colonne, gradient border-top, social links, copyright, mini-sitemap.
- Assicurati che TUTTI i tab abbiano contenuto reale (riempi eventuali placeholder rimasti).
- Fix finale: assicura che tutta la navigazione funzioni, i tab si switchino, gli scroll-reveal funzionino.
- Restituisce IL FILE HTML FINALE COMPLETO E PRONTO ALLA PRODUZIONE.

REGOLA CRITICA: Ogni task.task deve essere una stringa descrittiva DETTAGLIATA (min 3 righe) che spiega ESATTAMENTE cosa costruire, quali effetti applicare, quali sezioni creare. NON essere generico. Menziona nomi di classi, effetti CSS specifici, strutture JS.

Rispondi ESCLUSIVAMENTE con un array JSON di 5 elementi:
[{{"id": 1, "task": "descrizione ultra-dettagliata...", "role": "Master Shell Architect"}}, ...]
ZERO testo fuori dal JSON. ZERO markdown backticks. Solo l'array grezzo."""
    system_prompt = system_prompt.replace("'", "\"")
    
    analyzer_messages = [{"role": "user", "content": f"{system_prompt}\n\nRichiesta: {req.prompt}"}]
    
    try:
        try:
            response = await asyncio.wait_for(
                rich_text_tester.simulate_user_flow(manager_account, analyzer_messages, req.model),
                timeout=1200.0  # Alzato da 120s a 600s (10 minuti)
            )
        finally:
            # 🔥 Brucia il manager anche se la scheda viene chiusa durante l'analisi
            db_manager.burn_kamikaze_account(manager_account['id'])
            
        # 🔥 FIX: RIMOZIONE DOPPIO JSON E MULTILINE (HIVE PLANNER) 🔥
        # Estrae in modo puramente parentetico il primo JSON (array) valido 
        # ignorando tutte le stringhe di contorno o duplicati di scraping.
        response = extract_clean_json(response)
        
        # --- ESTRAZIONE JSON ROBUSTA (RICERCA MULTIPLA) ---
        import re
        logger.info(f"[HIVE] Risposta grezza Analizzatore ricevuta ({len(response)} chars)")
        
        # Cerchiamo tutti i blocchi che iniziano con [ e finiscono con ]
        clean_json = None
        candidates = re.finditer(r'\[\s*\{.*\}\s*\]', response, re.DOTALL)
        
        best_plan = None
        for candidate in candidates:
            try:
                candidate_text = candidate.group(0)
                # Pulizia blocchi markdown se rimasti nel match
                if "```" in candidate_text:
                    candidate_text = candidate_text.split("```")[0].strip()
                
                # Prova parsing
                parsed = json.loads(candidate_text)
                if isinstance(parsed, list) and len(parsed) > 0 and 'task' in parsed[0]:
                    if best_plan is None or len(str(parsed)) > len(str(best_plan)):
                        best_plan = parsed
            except:
                continue
        
        if best_plan:
            plan = best_plan
        else:
            # Ultima chance: pulizia drastica del testo
            try:
                start = response.find('[')
                end = response.rfind(']') + 1
                if start != -1 and end != 0:
                    plan = json.loads(response[start:end])
                else: 
                    raise ValueError("Nessun array JSON trovato")
            except Exception as e2:
                logger.error(f"[HIVE] Fallimento totale parsing: {e2}")
                raise ValueError(f"Impossibile estrarre un piano valido dalla risposta: {response[:200]}...")



        logger.info(f"[HIVE] Piano generato con successo: {len(plan)} task identificati.")
        return {"plan": plan, "prompt_original": req.prompt}
    except Exception as e:
        logger.error(f"[HIVE] Errore critico in Fase 1: {e}")
        logger.error(f"[HIVE] Risposta fallata dell'AI: '{response if 'response' in locals() else 'NESSUNA RISPOSTA'}'")
        raise HTTPException(status_code=500, detail=f"Errore Pianificazione: {str(e)}")

@app.post("/v1/qa/execute")
async def execute_qa(req: ExecuteRequest):
    """SISTEMA A SCHEDE (Tab-based) CON MIX STILISTICO FORZATO - NO LIMITS"""
    accounts = db_manager.get_available_accounts()
    required_accounts = len(req.tasks)
    
    # Teniamo 2 account di scorta in caso di ban/errore di rete temporaneo di un singolo nodo
    safe_margin_accounts = required_accounts + 2 
    
    if len(accounts) < safe_margin_accounts:
        logger.info(f"[HIVE-TABS] Account insufficienti. Ne servono {safe_margin_accounts}. Avvio farming...")
        for _ in range(safe_margin_accounts - len(accounts)):
            await account_farmer.HydraFarmer().farm_account()
            await asyncio.sleep(2)
        accounts = db_manager.get_available_accounts()
        if len(accounts) < required_accounts:
            raise HTTPException(status_code=503, detail="Farming fallito. Riprova.")

    conv_id = req.conversation_id or str(uuid.uuid4())
    current_html_file = "" 
    account_index = 0

    logger.info("[HIVE-TABS] Avvio Costruzione a Schede Senza Limiti di Grandezza...")

    for i, task in enumerate(req.tasks):
        task_id = task.get('id', i+1)
        role = task.get('role', 'Elite Developer')
        desc = task.get('task', 'Costruisci la tua parte del portale')
        
        STYLE_BIBLE = """BIBBIA STILISTICA (rispetta sempre questi principi):
- Qualità Awwwards Site of the Year: ogni elemento deve essere intenzionale e curato
- CSS custom properties per tutto: usa var(--color-primary), var(--font-display), etc.
- Animazioni con cubic-bezier(0.16, 1, 0.3, 1) per feel premium
- Tipografia fluida con clamp(): mai px fissi per i titoli
- Layout con CSS Grid + Flexbox combinati, mai float, mai table
- Hover states su TUTTO: links, buttons, cards, immagini
- Zero Lorem Ipsum: contenuto realistico e specifico alla richiesta
- Zero librerie esterne eccetto Google Fonts
- Mobile responsive con breakpoint a 768px e 480px
- Commenti CSS organizzati per sezione: /* === SECTION NAME === */"""

        if i == 0:
            context_msg = f"""[SISTEMA HIVE — NODO 1 — MASTER SHELL ARCHITECT]
Sei un Senior Frontend Developer specializzato in siti premiati da Awwwards, CSS Design Awards e FWA.

RICHIESTA CLIENTE: "{req.prompt_original}"

{STYLE_BIBLE}

IL TUO TASK SPECIFICO: {desc}

REGOLE ASSOLUTE PER IL NODO 1:
1. Restituisci UN UNICO file HTML completo dentro un blocco ```html. Zero altri testi.
2. Il file deve avere: <!DOCTYPE html>, <html>, <head> completo (meta charset, viewport, title, Google Fonts link), <body>, tutto il CSS in un <style> tag, tutto il JS in un <script> tag prima di </body>.
3. Crea ESATTAMENTE 4-5 tab nella navigazione. Ogni tab corrisponde a un <section id="tab-N" class="tab-panel"> con dentro solo un commento <!-- NODO N COMPLETERÀ QUESTA SEZIONE -->.
4. Il design della navbar e del tab-switcher deve essere PREMIUM: usa le top trends indicate nel brief, non fare una navbar generica.
5. Includi nel CSS: :root con ALMENO 12 custom properties (colori, font, spacing, timing), reset moderno, base typography.
6. Il JS tab engine deve: mostrare/nascondere sezioni, aggiornare classe .is-active sull'indicator, aggiungere transizione fade (opacity + transform) tra tab.
7. Includi decorazioni CSS globali nel body: es. noise overlay con SVG data URI in body::after, o gradient mesh animato come background.

Restituisci SOLO il blocco ```html con l'intero file."""
        else:
            context_msg = f"""[SISTEMA HIVE — NODO {task_id} — PIPELINE CUMULATIVA]
Sei un Senior Frontend Developer. Stai lavorando in una pipeline sequenziale dove ogni nodo riceve il file HTML completo costruito fino ad ora e lo arricchisce con il suo task specifico.

RICHIESTA ORIGINALE DEL CLIENTE: "{req.prompt_original}"

{STYLE_BIBLE}

═══════════════════════════════════════
FILE HTML CUMULATIVO (prodotto dai nodi precedenti — NON riscrivere da zero, ESPANDI):
```html
{current_html_file}
```
═══════════════════════════════════════

IL TUO TASK SPECIFICO PER QUESTO NODO: {desc}

REGOLE ASSOLUTE:
1. Restituisci L'INTERO FILE HTML aggiornato in un blocco ```html. Non fare riassunti, non tagliare sezioni.
2. Trova i commenti placeholder <!-- NODO {task_id} COMPLETERÀ QUESTA SEZIONE --> nella sezione tab corrispondente e SOSTITUISCILI con contenuto HTML ricco e realistico.
3. Aggiungi il CSS della tua sezione IN FONDO al blocco <style> esistente (non sovrascrivere le regole precedenti).
4. Aggiungi il JS della tua sezione IN FONDO al blocco <script> esistente.
5. Usa classi BEM con prefisso tab{task_id}: .tab{task_id}__hero, .tab{task_id}__card, etc. per evitare collisioni.
6. Il contenuto deve essere SPECIFICO alla richiesta del cliente, non generico. Zero Lorem Ipsum.
7. Ogni element interattivo nella tua sezione deve avere hover state e transizione.
8. SE sei il Nodo 5 (finale): riempi TUTTI i placeholder rimasti, aggiungi footer luxury, aggiungi cursor custom JS, assicura che ogni tab abbia contenuto reale.

Restituisci SOLO il blocco ```html con l'INTERO file aggiornato."""

        messages = [{"role": "user", "content": context_msg}]
        
        # Rotazione account 
        account = accounts[account_index % len(accounts)]
        account_index += 1
        
        try:
            logger.info(f"[HIVE-TABS] Nodo {task_id} ({account.get('email')}) in esecuzione...")
            response_text = await rich_text_tester.simulate_user_flow(account, messages, req.model)
            
            # Estrazione blocco html se presente, altrimenti usa tutta la risposta
            code_match = re.search(r"```html\n(.*?)```", response_text, re.DOTALL | re.IGNORECASE)
            if code_match:
                current_html_file = code_match.group(1).strip()
            else:
                # Fallback se non usa markdown
                current_html_file = response_text.strip()
            
            db_manager.burn_kamikaze_account(account['id'])
            logger.info(f"[HIVE-TABS] Nodo {task_id} completato.")
        except Exception as e:
            logger.error(f"[HIVE-TABS] Errore critico nel nodo {task_id}: {e}")
            continue

    # Salvataggio finale
    db_manager.save_message(conv_id, "assistant", f"Sito web a schede completato:\n\n```html\n{current_html_file}\n```")
    
    return {"status": "ok", "html": current_html_file, "conversation_id": conv_id}

# ── 7. OPENAI DROP-IN API (VSCODE / CURSOR INTEGRATION) ──
# Rotta completamente isolata dal resto di Hydra. Ignora il DB per non inquinare 
# le tue chat web, e funge solo da "ponte" per gli IDE di sviluppo.

class OpenAIRequest(BaseModel):
    model: str = "sonnet" # Fallback
    messages: list[dict]
    stream: Optional[bool] = False
    temperature: Optional[float] = None
    # G0DM0D3 extra fields
    openrouter_api_key: Optional[str] = None
    max_tokens: Optional[int] = None
    top_p: Optional[float] = None
    frequency_penalty: Optional[float] = None
    presence_penalty: Optional[float] = None
    godmode: Optional[bool] = False
    autotune: Optional[bool] = True
    parseltongue: Optional[bool] = True
    stm_modules: Optional[list] = None
    contribute_to_dataset: Optional[bool] = False

@app.post("/openai/v1/chat/completions")
async def openai_drop_in(req: OpenAIRequest):
    # ── Mappa model ID OpenRouter → nome Hydra/Use.ai ──
    req.model = map_model_to_hydra(req.model or "sonnet")
    logger.info(f"[VSCODE API] Richiesta ricevuta da IDE. Modello: {req.model}, Stream: {req.stream}")
    if not req.messages: return JSONResponse(status_code=400, content={"error": "Nessun messaggio fornito"})
        
    user_msg = req.messages[-1]["content"]
    formatted_context = ""
    for msg in req.messages[:-1]:
        role = "UTENTE" if msg["role"] == "user" else "ASSISTENTE"
        formatted_context += f"### {role}:\n{msg['content']}\n\n"
    
    system_instruction = "[IMPORTANTE: Rispondi usando puro Markdown. Se scrivi codice, usa SEMPRE i blocchi standard ```linguaggio ... ``` senza altre decorazioni.]\n\n"
    final_prompt = f"{system_instruction}[CONTESTO IDE]:\n{formatted_context}\n[DOMANDA]:\n{user_msg}" if formatted_context else f"{system_instruction}{user_msg}"
    context_block = [{"role": "user", "content": final_prompt}]
    
    accounts = db_manager.get_available_accounts()
    if not accounts: return JSONResponse(status_code=503, content={"error": "Nessun account. Avvia il Ghost Farmer in background!"})
    account = accounts[0] # Usa il primo libero
    
    import time

    if req.stream:
        # REAL-TIME STREAMING: Manda i dati a VS Code nel momento ESATTO in cui Playwright li legge!
        q = asyncio.Queue()
        
        async def on_chunk(text):
            await q.put(("chunk", text))
            
        async def run_playwright():
            try:
                await rich_text_tester.simulate_user_flow(account, context_block, req.model, chunk_callback=on_chunk)
                await q.put(("done", ""))
            except Exception as e:
                await q.put(("error", str(e)))
            finally:
                db_manager.burn_kamikaze_account(account['id'])
                
        asyncio.create_task(run_playwright())

        async def real_streamer():
            base_chunk = {
                "id": f"chatcmpl-{uuid.uuid4().hex[:8]}", "object": "chat.completion.chunk",
                "created": int(time.time()), "model": req.model,
                "choices": [{"index": 0, "delta": {}, "finish_reason": None}]
            }
            # 1. Anti-Timeout: Invia il primo chunk IMMEDIATAMENTE così VS Code non scollega la rete
            start_chunk = json.loads(json.dumps(base_chunk))
            start_chunk["choices"][0]["delta"] = {"role": "assistant", "content": ""}
            yield f"data: {json.dumps(start_chunk)}\n\n"

            # 2. Riceve i chunk live da Playwright e li inoltra a VS Code a velocità reale
            while True:
                msg_type, content = await q.get()
                if msg_type == "chunk":
                    chunk_data = json.loads(json.dumps(base_chunk))
                    chunk_data["choices"][0]["delta"] = {"content": content}
                    yield f"data: {json.dumps(chunk_data)}\n\n"
                elif msg_type in ["done", "error"]:
                    if msg_type == "error":
                        err_chunk = json.loads(json.dumps(base_chunk))
                        err_chunk["choices"][0]["delta"] = {"content": f"\n\n**Errore Motore:** {content}"}
                        yield f"data: {json.dumps(err_chunk)}\n\n"
                        
                    end_chunk = json.loads(json.dumps(base_chunk))
                    end_chunk["choices"][0]["finish_reason"] = "stop"
                    yield f"data: {json.dumps(end_chunk)}\n\n"
                    yield "data: [DONE]\n\n"
                    break
                    
        return StreamingResponse(real_streamer(), media_type="text/event-stream")
    else:
        # Fallback se non usa lo streaming

        try:
            # 🔥 DEVE ESSERE COSI: Passiamo None come ultimo parametro (per il websocket)
            response_text = await rich_text_tester.simulate_user_flow(
                account=account,
                messages=context_block,
                target_model=req.model,
                websocket=None
            )
        finally:
             db_manager.burn_kamikaze_account(account['id'])
        return {
            "id": f"chatcmpl-{uuid.uuid4().hex[:8]}", "object": "chat.completion",
            "created": int(time.time()), "model": req.model,
            "choices": [{"index": 0, "message": {"role": "assistant", "content": response_text}, "finish_reason": "stop"}]
        }

# ── IL DEMONE FANTASMA (GHOST FARMER) ──
async def ghost_farmer_daemon():
    """Gira perennemente in background e assicura di avere sempre 5 account carichi."""
    logger.info("👻 [GHOST FARMER] Demone auto-ricarica attivato in background.")
    while True:
        try:
            accounts = db_manager.get_available_accounts()
            # Manteniamo un buffer costante di 5 account pronti
            if len(accounts) < 5:
                logger.info(f"👻 [GHOST FARMER] Munizioni basse ({len(accounts)}/5). Avvio farming silenzioso...")
                farmer = account_farmer.HydraFarmer()
                await farmer.farm_account()
                # Pausa tattica dopo averne creato uno
                await asyncio.sleep(15) 
            else:
                # Se siamo pieni, dorme per 60 secondi
                await asyncio.sleep(60)
        except Exception as e:
            logger.error(f"👻 [GHOST FARMER] Errore nel demone: {e}")
            await asyncio.sleep(60)

# ==========================================================================
#  ENDPOINT 1: COMPETITOR RESEARCH
# ==========================================================================
@app.post("/v1/research")
async def research_competitor(req: ResearchRequest):
    """Fetcha il sito del competitor e ne estrae info strutturali per il Visual Director."""
    result = {
        "query": req.query, "url_fetched": None, "site_title": "", "meta_description": "",
        "nav_items": [], "h1_headings": [], "h2_headings": [], "sections_found": [],
        "color_hints": [], "font_hints": [], "tech_hints": [], "raw_text_snippet": "", "error": None
    }
    try:
        target_url = req.url
        if not target_url:
            clean = req.query.strip().lower()
            clean = re.sub(r'^(https?://)?(www\.)?', '', clean)
            clean = clean.split('/')[0].split(' ')[0]
            target_url = f"https://{clean}" if '.' in clean else f"https://www.{clean}.com"
        if not target_url.startswith('http'): target_url = f"https://{target_url}"
        result["url_fetched"] = target_url
        async with httpx.AsyncClient(timeout=60.0, follow_redirects=True) as client: # Alzato a 60s
            response = await client.get(target_url)
            html_content = response.text
        title_m = re.search(r'<title[^>]*>(.*?)</title>', html_content, re.I | re.S)
        if title_m: result["site_title"] = re.sub(r'<[^>]+>', '', title_m.group(1)).strip()[:200]
        meta_m = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']*)["\']', html_content, re.I)
        if meta_m: result["meta_description"] = meta_m.group(1).strip()[:500]
        nav_blocks = re.findall(r'<(?:nav|header)[^>]*>[\s\S]*?</(?:nav|header)>', html_content, re.I)
        nav_links = re.findall(r'<a[^>]*>\s*([^<]{2,50})\s*</a>', ' '.join(nav_blocks[:3]))
        result["nav_items"] = list(dict.fromkeys([re.sub(r'\s+', ' ', l).strip() for l in nav_links if 2 < len(l.strip()) < 50]))[:15]
        result["h1_headings"] = [re.sub(r'<[^>]+>', '', h).strip() for h in re.findall(r'<h1[^>]*>\s*([\s\S]{3,200}?)\s*</h1>', html_content, re.I)[:5]]
        result["h2_headings"] = [re.sub(r'<[^>]+>', '', h).strip() for h in re.findall(r'<h2[^>]*>\s*([\s\S]{3,200}?)\s*</h2>', html_content, re.I)[:10]]
        attrs = re.findall(r'(?:id|class)=["\']([a-z][\w-]{3,50})["\']', html_content, re.I)
        keywords = ['hero', 'header', 'footer', 'nav', 'search', 'product', 'category', 'cart']
        result["sections_found"] = list({s for s in attrs if any(k in s.lower() for k in keywords)})[:25]
        color_freq = {}
        for c in re.findall(r'#(?:[0-9a-fA-F]{3}){1,2}\b', html_content): color_freq[c.lower()] = color_freq.get(c.lower(), 0) + 1
        result["color_hints"] = [c for c, n in sorted(color_freq.items(), key=lambda x: -x[1]) if n > 2][:10]
        fonts = re.findall(r"font-family\s*:\s*['\"]?([A-Za-z][A-Za-z\s]{2,40})['\"]?", html_content)
        result["font_hints"] = list(dict.fromkeys([f.strip() for f in fonts]))[:6]
        tech_map = {'WooCommerce': r'woocommerce', 'WordPress': r'wp-content', 'Bootstrap': r'bootstrap', 'Tailwind': r'tailwind'}
        for tech, pat in tech_map.items():
            if re.search(pat, html_content, re.I): result["tech_hints"].append(tech)
        stripped = re.sub(r'<script[\s\S]*?</script>', '', html_content, flags=re.I)
        stripped = re.sub(r'<style[\s\S]*?</style>', '', stripped, flags=re.I)
        stripped = re.sub(r'<[^>]+>', ' ', stripped)
        result["raw_text_snippet"] = re.sub(r'\s+', ' ', stripped).strip()[:1500]
    except Exception as e: result["error"] = str(e)[:200]
    return result

# ==========================================================================
#  ENDPOINT 2: WP THEME VISUAL PREVIEW
# ==========================================================================
@app.post("/v1/wp-preview/start")
async def start_wp_preview(req: WPPreviewRequest):
    global _wp_preview_html, _wp_preview_theme
    try:
        css_raw = req.files.get('style.css', '')
        header_php = req.files.get('header.php', '')
        front_php = req.files.get('front-page.php', req.files.get('index.php', ''))
        footer_php = req.files.get('footer.php', '')
        def strip_php(code: str) -> str:
            code = re.sub(r'<\?php[\s\S]*?\?>', '', code)
            code = re.sub(r'<\?=[\s\S]*?\?>', '', code)
            code = re.sub(r'<\?php.*', '', code, flags=re.M)
            code = re.sub(r'\?>', '', code)
            return re.sub(r'\n{3,}', '\n\n', code).strip()
        css_clean = re.sub(r'^/\*[\s\S]*?\*/', '', css_raw, count=1).strip()
        font_imports = '\n'.join(re.findall(r'@import[^;]+;', css_clean))
        header_html, main_html, footer_html = strip_php(header_php), strip_php(front_php), strip_php(footer_php)
        ts = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
        theme_safe = html_lib.escape(req.theme_name)
        _wp_preview_html = f"<!DOCTYPE html><html><head><title>Preview — {theme_safe}</title>{font_imports}<style>{css_clean} body {{ padding-top: 38px !important; }}</style></head><body><div style='position:fixed;top:0;left:0;right:0;z-index:99999;background:linear-gradient(90deg,#6d28d9 0%,#4338ca 100%);color:#fff;padding:7px 18px;font-family:sans-serif;font-size:12px;display:flex;justify-content:space-between;'><b>🔮 Hydra WP Preview — {theme_safe}</b><span>{ts}</span></div>{header_html}{main_html}{footer_html}</body></html>"
        return {"status": "ok", "preview_url": "http://127.0.0.1:8000/v1/wp-preview"}
    except Exception as e: raise HTTPException(status_code=500, detail=str(e))

@app.get("/v1/wp-preview")
async def serve_wp_preview():
    if not _wp_preview_html: raise HTTPException(status_code=404, detail="No preview")
    return HTMLResponse(content=_wp_preview_html)

@app.on_event("startup")
async def startup_event():
    db_manager.init_db()
    # Sgancia il demone in background appena accendi Hydra!
    # asyncio.create_task(ghost_farmer_daemon())  <-- COMMENTATO PER NON FARLO PARTIRE

if __name__ == '__main__':
    import uvicorn
    uvicorn.run('hydra_engine:app', host='0.0.0.0', port=8000)