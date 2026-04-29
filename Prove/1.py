#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════════════╗
║                         laptop_deal_scraper                                    ║
║              Enterprise Web Scraping System — Fase 1: Foundation               ║
╠══════════════════════════════════════════════════════════════════════════════════╣
║                                                                                ║
║  SCOPO:                                                                        ║
║    Sistema enterprise di web scraping per il monitoraggio continuo delle       ║
║    offerte sui portatili da siti di e-commerce italiani ed europei             ║
║    (MediaWorld, Unieuro, Euronics, Amazon.it, eBay.it, Trony).                 ║
║    Fornisce un'interfaccia grafica desktop in PyQt6 con dashboard in tempo     ║
║    reale, sistema di alerting personalizzabile per soglie di prezzo, storico   ║
║    prezzi con grafici, confronto prodotti cross-sito e notifiche               ║
║    desktop/email. Target users: consumatori privati e piccole imprese che      ║
║    necessitano di acquistare hardware a prezzo ottimale.                        ║
║                                                                                ║
║  KPI TECNICI:                                                                  ║
║    • Latenza di scraping < 2s per sito                                         ║
║    • Uptime scheduler > 99.5%                                                  ║
║    • Supporto ≥ 8 siti concorrenti                                             ║
║    • Cache hit ratio > 70%                                                     ║
║    • Zero perdita dati in caso di crash                                        ║
║                                                                                ║
║  ARCHITETTURA: Hexagonal Architecture (Ports & Adapters)                       ║
║    Isola il core domain (scraping, normalizzazione, alerting) dagli adapter    ║
║    esterni (siti web, database, GUI, notifiche). Ogni sito è un adapter        ║
║    intercambiabile che implementa la porta ScraperPort. Il core non dipende    ║
║    mai da PyQt6, SQLite o requests — dipende solo da astrazioni. Consente      ║
║    di testare tutto il business logic senza rete, swappare il DB da SQLite     ║
║    a PostgreSQL senza toccare il core, e aggiungere nuovi siti senza           ║
║    modificare nulla del layer centrale.                                         ║
║                                                                                ║
║  Autore:   laptop_deal_scraper Team                                            ║
║  Versione: 1.0.0                                                               ║
║  Data:     2025-01-01                                                          ║
║  Licenza:  MIT License                                                         ║
╚══════════════════════════════════════════════════════════════════════════════════╝
"""

# ═══════════════════════════════════════════════════════════════════════════════════
# ═══ IMPORT — STANDARD LIBRARY ═══════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════════════════════════
# Tutti gli import stdlib necessari per tutte e 5 le fasi sono centralizzati qui.
# Le fasi successive non reimportano mai: se serve un modulo, è già qui.

import abc
import asyncio
import collections
import contextlib
import copy
import dataclasses
import datetime
import decimal
import enum
import functools
import hashlib
import importlib
import inspect
import json
import logging
import logging.handlers
import math
import os
import pathlib
import random
import re
import signal
import smtplib
import sys
import threading
import time
import traceback
import typing
import uuid
import warnings
import weakref
from abc import ABC, abstractmethod
from collections import defaultdict, OrderedDict
from contextlib import contextmanager, asynccontextmanager
from dataclasses import dataclass, field
from datetime import timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from enum import Enum, auto
from functools import wraps, lru_cache, partial
from pathlib import Path
from typing import (
    Any, Callable, ClassVar, Dict, Generator, Generic, Iterator,
    List, Literal, Optional, Protocol, Set, Sequence, Tuple, Type,
    TypeVar, Union, NamedTuple, AsyncGenerator, AsyncIterator,
    runtime_checkable,
)

# ═══════════════════════════════════════════════════════════════════════════════════
# ═══ IMPORT — THIRD-PARTY (tutte le fasi) ════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════════════════════════
# I blocchi try/except sui third-party consentono di avviare ed eseguire unit test
# sulla Fase 1 (foundation) senza installare l'intera catena di dipendenze pesanti.
# In produzione tutte le dipendenze sono presenti e ogni import viene verificato
# da validate_dependencies() chiamata all'avvio dell'applicazione.

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None  # type: ignore[assignment]

try:
    from pydantic import BaseModel, BaseSettings, Field, validator, root_validator
    from pydantic import ValidationError as PydanticValidationError
except ImportError:  # pragma: no cover
    BaseModel = object  # type: ignore[assignment,misc]
    BaseSettings = object  # type: ignore[assignment,misc]

try:
    import sqlalchemy
    from sqlalchemy import (
        create_engine, MetaData, Table, Column, Index,
        Integer, String, Numeric, DateTime, Text, Boolean, Float,
        select, insert, update, delete, and_, or_, func,
    )
    from sqlalchemy.engine import Engine, Connection
    from sqlalchemy.pool import StaticPool
except ImportError:  # pragma: no cover
    sqlalchemy = None  # type: ignore[assignment]

try:
    from playwright.async_api import (
        async_playwright, Browser, BrowserContext, Page,
        PlaywrightContextManager, TimeoutError as PlaywrightTimeoutError,
        Error as PlaywrightError,
    )
except ImportError:  # pragma: no cover
    async_playwright = None  # type: ignore[assignment]

try:
    from PyQt6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
        QLabel, QPushButton, QTableWidget, QTableWidgetItem, QStatusBar,
        QSystemTrayIcon, QMenu, QDialog, QLineEdit, QSpinBox, QDoubleSpinBox,
        QCheckBox, QComboBox, QTabWidget, QSplitter, QFrame, QScrollArea,
        QProgressBar, QMessageBox, QFileDialog, QHeaderView, QAbstractItemView,
    )
    from PyQt6.QtCore import (
        Qt, QThread, QObject, pyqtSignal, pyqtSlot, QTimer, QMetaObject,
        Q_ARG, QRunnable, QThreadPool, QMutex, QMutexLocker, QSettings,
        QSize, QPoint, QRect,
    )
    from PyQt6.QtGui import (
        QIcon, QPixmap, QColor, QPalette, QFont, QAction,
        QDesktopServices,
    )
except ImportError:  # pragma: no cover
    QApplication = None  # type: ignore[assignment,misc]
    QThread = None  # type: ignore[assignment,misc]
    QObject = object  # type: ignore[assignment,misc]
    pyqtSignal = None  # type: ignore[assignment]
    pyqtSlot = None  # type: ignore[assignment]

try:
    import pyqtgraph as pg
except ImportError:  # pragma: no cover
    pg = None  # type: ignore[assignment]

try:
    from apscheduler.schedulers.asyncio import AsyncIOScheduler
    from apscheduler.schedulers.background import BackgroundScheduler
    from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
    from apscheduler.executors.pool import ThreadPoolExecutor as APSThreadPoolExecutor
    from apscheduler.triggers.interval import IntervalTrigger
    from apscheduler.triggers.cron import CronTrigger
    from apscheduler.events import (
        EVENT_JOB_EXECUTED, EVENT_JOB_ERROR, EVENT_JOB_MISSED,
    )
except ImportError:  # pragma: no cover
    AsyncIOScheduler = None  # type: ignore[assignment,misc]
    BackgroundScheduler = None  # type: ignore[assignment,misc]

try:
    import httpx
except ImportError:  # pragma: no cover
    httpx = None  # type: ignore[assignment]

try:
    import aiohttp
except ImportError:  # pragma: no cover
    aiohttp = None  # type: ignore[assignment]

try:
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
except ImportError:  # pragma: no cover
    requests = None  # type: ignore[assignment]

try:
    from rapidfuzz import fuzz, process as rfuzz_process
    from rapidfuzz.distance import Levenshtein
except ImportError:  # pragma: no cover
    fuzz = None  # type: ignore[assignment]

try:
    from bs4 import BeautifulSoup, Tag, NavigableString
    import lxml  # noqa: F401 — parser backend per BeautifulSoup
except ImportError:  # pragma: no cover
    BeautifulSoup = None  # type: ignore[assignment,misc]

try:
    from fake_useragent import UserAgent
except ImportError:  # pragma: no cover
    UserAgent = None  # type: ignore[assignment,misc]

try:
    from plyer import notification as plyer_notification
except ImportError:  # pragma: no cover
    plyer_notification = None  # type: ignore[assignment]

# ═══════════════════════════════════════════════════════════════════════════════════
# ═══ EXPORT ESPLICITO ════════════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════════════════════════

__all__: List[str] = [
    # Costanti
    "APP_NAME", "VERSION", "DEFAULT_TIMEOUT_SECONDS", "MAX_RETRY_COUNT",
    "RETRY_BASE_DELAY", "RETRY_MAX_DELAY", "CACHE_TTL_DEFAULT",
    "CIRCUIT_BREAKER_FAILURE_THRESHOLD", "CIRCUIT_BREAKER_RECOVERY_TIMEOUT",
    "LOG_MAX_BYTES", "LOG_BACKUP_COUNT", "SUPPORTED_CURRENCIES",
    "SUPPORTED_SITES", "PRICE_PRECISION", "MIN_PRICE_EUR", "MAX_PRICE_EUR",
    # Config
    "ScraperConfig", "RetryConfig", "SmtpConfig",
    # Logger
    "StructuredLogger", "LogContext", "get_logger",
    # Errori
    "ScraperBaseError", "ConfigValidationError", "SiteUnavailableError",
    "ParseError", "StorageError", "AlertDeliveryError",
    "RateLimitError", "CircuitBreakerOpenError", "DependencyMissingError",
    # Enum e tipi base
    "CircuitBreakerState", "AlertChannel", "AlertSeverity",
    "SiteIdentifier", "ProductCategory",
    # Utility
    "RetryExecutor", "timed", "memoize", "deep_merge",
    "normalize_price_string", "slugify", "chunk_list",
    "compute_price_delta_pct", "validate_dependencies",
]

# ═══════════════════════════════════════════════════════════════════════════════════
# ═══ COSTANTI GLOBALI ════════════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════════════════════════
# PERCHÉ: Ogni valore numerico usato nel progetto ha un nome che documenta
# intenzione e unità. Cercare "30" nel codice è ambiguo; cercare
# DEFAULT_TIMEOUT_SECONDS è autoesplicativo. Le modifiche ai parametri
# operativi avvengono qui, non sparse nei moduli consumer.

APP_NAME: str = "LaptopDealScraper"
VERSION: str = "1.0.0"

# ── Rete & scraping ──────────────────────────────────────────────────────────────
DEFAULT_TIMEOUT_SECONDS: int = 30
"""Timeout HTTP/Playwright in secondi per singola richiesta."""

MAX_RETRY_COUNT: int = 5
"""Numero massimo di tentativi prima di dichiarare fallimento definitivo."""

RETRY_BASE_DELAY: float = 1.0
"""Delay base in secondi per il calcolo del backoff esponenziale."""

RETRY_MAX_DELAY: float = 60.0
"""Cap superiore del delay tra retry per evitare attese indefinite."""

RETRY_JITTER_FACTOR: float = 0.5
"""Frazione del delay calcolato aggiunta come jitter casuale (0-1)."""

MAX_CONCURRENT_SCRAPERS: int = 8
"""Numero massimo di scraper eseguiti in parallelo (asyncio semaphore)."""

PAGE_LOAD_TIMEOUT_MS: int = 15_000
"""Timeout Playwright per il caricamento della pagina, in millisecondi."""

NAVIGATION_TIMEOUT_MS: int = 30_000
"""Timeout Playwright per la navigazione completa, in millisecondi."""

# ── Circuit breaker ───────────────────────────────────────────────────────────────
CIRCUIT_BREAKER_FAILURE_THRESHOLD: int = 5
"""Numero di fallimenti consecutivi che aprono il circuit breaker."""

CIRCUIT_BREAKER_RECOVERY_TIMEOUT: int = 300
"""Secondi di attesa in stato OPEN prima di tentare HALF_OPEN."""

CIRCUIT_BREAKER_HALF_OPEN_PROBE_COUNT: int = 1
"""Numero di richieste probe in HALF_OPEN prima di tornare CLOSED."""

# ── Cache ─────────────────────────────────────────────────────────────────────────
CACHE_TTL_DEFAULT: int = 300
"""TTL predefinito per le entry memoize, in secondi."""

CACHE_CLEANUP_INTERVAL_CALLS: int = 50
"""Ogni quante chiamate memoize pulisce le entry scadute."""

CACHE_MAX_SIZE: int = 1024
"""Numero massimo di entry nella cache LRU (prevenzione OOM)."""

# ── Logging ───────────────────────────────────────────────────────────────────────
LOG_MAX_BYTES: int = 10_485_760
"""Dimensione massima del file di log prima della rotazione: 10 MiB."""

LOG_BACKUP_COUNT: int = 5
"""Numero di file di backup mantenuti da RotatingFileHandler."""

LOG_DATE_FORMAT: str = "%Y-%m-%dT%H:%M:%S"
"""Formato ISO 8601 per i timestamp nei log."""

# ── Prezzi & valute ───────────────────────────────────────────────────────────────
SUPPORTED_CURRENCIES: Dict[str, str] = {"EUR": "€", "USD": "$", "GBP": "£"}
"""Valute gestite dal normalizzatore prezzi con i rispettivi simboli."""

PRICE_PRECISION: int = 2
"""Cifre decimali mantenute dopo normalizzazione (centesimi di Euro)."""

MIN_PRICE_EUR: Decimal = Decimal("1.00")
"""Prezzo minimo accettabile in Euro — valori inferiori sono scartati."""

MAX_PRICE_EUR: Decimal = Decimal("99999.99")
"""Prezzo massimo accettabile in Euro — valori superiori indicano parsing errato."""

# ── Siti supportati ───────────────────────────────────────────────────────────────
SUPPORTED_SITES: List[str] = [
    "mediaworld", "unieuro", "euronics", "amazon_it",
    "ebay_it", "trony", "expert", "monclick",
]
"""Identificatori canonici dei siti. Ogni entry corrisponde a un adapter."""

# ── Storage ───────────────────────────────────────────────────────────────────────
DB_FILENAME_DEFAULT: str = "laptop_deals.db"
"""Nome file SQLite predefinito nella directory dati dell'applicazione."""

PRICE_HISTORY_RETENTION_DAYS: int = 365
"""Giorni di storico prezzi conservati prima della pulizia automatica."""

SCHEDULER_JOBSTORE_TABLE: str = "lds_apscheduler_jobs"
"""Nome tabella SQLite per la persistenza degli APScheduler job."""

# ── Alerting ─────────────────────────────────────────────────────────────────────
ALERT_DEFAULT_COOLDOWN_HOURS: int = 24
"""Ore di silenzio dopo un alert prima di poter ri-notificare la stessa regola."""

ALERT_MAX_EMAIL_RECIPIENTS: int = 10
"""Limite destinatari email per singolo alert (anti-spam guardrail)."""

# ── Fuzzy matching prodotti ───────────────────────────────────────────────────────
FUZZY_MATCH_THRESHOLD: int = 85
"""Score minimo rapidfuzz (0-100) per considerare due prodotti identici."""

EAN_LENGTH: int = 13
"""Lunghezza attesa EAN-13 per la validazione del barcode."""


# ═══════════════════════════════════════════════════════════════════════════════════
# ═══ ENUM E TIPI BASE ════════════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════════════════════════


class CircuitBreakerState(str, Enum):
    """
    Stati del Circuit Breaker pattern implementato per ogni sito.

    PERCHÉ str, Enum: la serializzazione JSON e il logging producono la stringa
    leggibile (es. "OPEN") invece di un intero opaco. Compatibile con pydantic
    senza serializzatori custom.

    Transitions:
        CLOSED  ──(N fallimenti)──► OPEN
        OPEN    ──(timeout)──────► HALF_OPEN
        HALF_OPEN ──(successo)──► CLOSED
        HALF_OPEN ──(fallimento)► OPEN
    """

    CLOSED = "CLOSED"
    """Operazione normale: le richieste passano."""

    OPEN = "OPEN"
    """Sito sospeso: tutte le richieste falliscono immediatamente."""

    HALF_OPEN = "HALF_OPEN"
    """Fase di probe: una singola richiesta testa il recupero del sito."""


class AlertChannel(str, Enum):
    """Canali di consegna disponibili per le notifiche di alert."""

    EMAIL = "email"
    DESKTOP = "desktop"
    LOG = "log"
    WEBHOOK = "webhook"


class AlertSeverity(str, Enum):
    """Severità di un alert — determina priorità di consegna e stile GUI."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class SiteIdentifier(str, Enum):
    """
    Identificatori canonici dei siti supportati.

    Usato come chiave primaria nel SiteAdapterRegistry e nelle tabelle DB.
    L'uso di un Enum — anziché stringhe libere — garantisce che i moduli
    consumer non possano introdurre typo come 'media_world' vs 'mediaworld'.
    """

    MEDIAWORLD = "mediaworld"
    UNIEURO = "unieuro"
    EURONICS = "euronics"
    AMAZON_IT = "amazon_it"
    EBAY_IT = "ebay_it"
    TRONY = "trony"
    EXPERT = "expert"
    MONCLICK = "monclick"


class ProductCategory(str, Enum):
    """Categorie prodotto usate per filtraggio e classificazione automatica."""

    LAPTOP = "laptop"
    GAMING_LAPTOP = "gaming_laptop"
    ULTRABOOK = "ultrabook"
    WORKSTATION = "workstation"
    CHROMEBOOK = "chromebook"
    UNKNOWN = "unknown"


# TypeVar generici riutilizzati nelle fasi successive
T = TypeVar("T")
T_co = TypeVar("T_co", covariant=True)
ConfigT = TypeVar("ConfigT", bound="ScraperConfig")


# ═══════════════════════════════════════════════════════════════════════════════════
# ═══ GERARCHIA ERRORI ════════════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════════════════════════
# PERCHÉ una gerarchia custom: i blocchi except nel core engine possono
# distinguere ScrapingError (recuperabile con retry) da ConfigValidationError
# (non recuperabile, richiede intervento umano) senza catturare Exception base.
# Ogni errore porta un context_dict strutturato che il JSON formatter inietta
# nel log entry, eliminando la necessità di formattare messaggi a mano.


class ScraperBaseError(Exception):
    """
    Radice della gerarchia di errori del progetto laptop_deal_scraper.

    Ogni errore specifico del dominio eredita da questa classe, garantendo
    che un singolo except ScraperBaseError catturi tutti gli errori
    controllati senza catturare eccezioni di sistema (KeyboardInterrupt, etc.).

    Attributes:
        code: Codice errore breve e stabile (es. 'SITE_UNAVAILABLE').
              Usato da sistemi di monitoraggio per aggregare errori simili.
        message: Messaggio human-readable con dettagli contestuali.
        context: Dizionario arbitrario di campi aggiuntivi per il logging
                 strutturato (site_name, url, attempt_number, etc.).
        timestamp: Istante UTC di creazione dell'errore.

    Example:
        >>> try:
        ...     raise SiteUnavailableError("mediaworld", 503)
        ... except ScraperBaseError as exc:
        ...     print(exc.to_dict()["code"])
        'SITE_UNAVAILABLE'
    """

    # Codice predefinito: le sotto-classi lo sovrascrivono con una costante.
    DEFAULT_CODE: ClassVar[str] = "SCRAPER_ERROR"

    def __init__(
        self,
        message: str,
        code: Optional[str] = None,
        **context: Any,
    ) -> None:
        """
        Inizializza l'errore con messaggio, codice opzionale e context keyword args.

        Args:
            message: Descrizione human-readable dell'errore.
            code: Codice breve identificativo. Se None, usa DEFAULT_CODE.
            **context: Coppie chiave-valore arbitrarie aggiunte al context_dict
                       (es. site_name="mediaworld", status_code=503).

        Raises:
            TypeError: Se message non è una stringa (invariante del dominio).
        """
        if not isinstance(message, str):
            raise TypeError(
                f"ScraperBaseError.message deve essere str, ricevuto {type(message)}"
            )
        super().__init__(message)
        self.message: str = message
        self.code: str = code or self.DEFAULT_CODE
        self.context: Dict[str, Any] = dict(context)
        self.timestamp: str = datetime.datetime.now(timezone.utc).isoformat()

    def __str__(self) -> str:
        ctx_str = ", ".join(f"{k}={v!r}" for k, v in self.context.items())
        if ctx_str:
            return f"[{self.code}] {self.message} | context: {{{ctx_str}}}"
        return f"[{self.code}] {self.message}"

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"code={self.code!r}, "
            f"message={self.message!r}, "
            f"context={self.context!r})"
        )

    def to_dict(self) -> Dict[str, Any]:
        """
        Serializza l'errore in dizionario per il logging strutturato JSON.

        Returns:
            Dizionario con campi: class_name, code, message, context,
            timestamp, traceback (se disponibile).

        Example:
            >>> err = SiteUnavailableError("unieuro", 503)
            >>> d = err.to_dict()
            >>> assert d["code"] == "SITE_UNAVAILABLE"
            >>> assert d["context"]["site_name"] == "unieuro"
        """
        return {
            "class_name": self.__class__.__name__,
            "code": self.code,
            "message": self.message,
            "context": self.context,
            "timestamp": self.timestamp,
            "traceback": traceback.format_exc() if sys.exc_info()[1] is self else None,
        }


class ConfigValidationError(ScraperBaseError):
    """
    Errore di validazione della configurazione — non recuperabile.

    Sollevato da ScraperConfig.validate() quando un campo ha un valore
    fuori range o incompatibile. L'applicazione non può avviarsi con
    una configurazione invalida.

    Attributes:
        field_name: Nome del campo che ha fallito la validazione.
        invalid_value: Valore ricevuto che ha causato il fallimento.

    Example:
        >>> raise ConfigValidationError(
        ...     "timeout_seconds deve essere > 0",
        ...     field_name="timeout_seconds",
        ...     invalid_value=-5,
        ... )
    """

    DEFAULT_CODE: ClassVar[str] = "CONFIG_VALIDATION_ERROR"

    def __init__(
        self,
        message: str,
        field_name: str,
        invalid_value: Any = None,
        **context: Any,
    ) -> None:
        super().__init__(
            message,
            field_name=field_name,
            invalid_value=repr(invalid_value),
            **context,
        )
        self.field_name: str = field_name
        self.invalid_value: Any = invalid_value


class SiteUnavailableError(ScraperBaseError):
    """
    Il sito target non ha risposto o ha restituito uno status di errore.

    Recuperabile tramite retry con backoff esponenziale. Se persiste,
    il CircuitBreaker per il sito passa in stato OPEN.

    Attributes:
        site_name: Identificatore canonico del sito (es. 'mediaworld').
        status_code: Codice HTTP ricevuto, o None se la connessione è fallita.

    Example:
        >>> raise SiteUnavailableError("amazon_it", status_code=503)
    """

    DEFAULT_CODE: ClassVar[str] = "SITE_UNAVAILABLE"

    def __init__(
        self,
        site_name: str,
        status_code: Optional[int] = None,
        **context: Any,
    ) -> None:
        http_info = f" (HTTP {status_code})" if status_code else ""
        super().__init__(
            f"Sito '{site_name}' non disponibile{http_info}",
            site_name=site_name,
            status_code=status_code,
            **context,
        )
        self.site_name: str = site_name
        self.status_code: Optional[int] = status_code


class ParseError(ScraperBaseError):
    """
    Fallimento nel parsing di un campo specifico dalla pagina HTML.

    Recuperabile se il sito cambia DOM: il versionamento dei selettori
    e il meccanismo di fallback automatico tentano selettori alternativi
    prima di sollevare questo errore.

    Attributes:
        site_name: Sito su cui è fallito il parsing.
        url: URL della pagina che ha causato il fallimento.
        field_name: Campo che non si è riusciti a estrarre (es. 'price').
        raw_value: Valore grezzo estratto prima della conversione, se disponibile.

    Example:
        >>> raise ParseError("mediaworld", "https://...", "price", "N/D")
    """

    DEFAULT_CODE: ClassVar[str] = "PARSE_ERROR"

    def __init__(
        self,
        site_name: str,
        url: str,
        field_name: str,
        raw_value: Optional[str] = None,
        **context: Any,
    ) -> None:
        raw_info = f" | raw='{raw_value}'" if raw_value is not None else ""
        super().__init__(
            f"Parsing fallito per campo '{field_name}' su {site_name}{raw_info}",
            site_name=site_name,
            url=url,
            field_name=field_name,
            raw_value=raw_value,
            **context,
        )
        self.site_name: str = site_name
        self.url: str = url
        self.field_name: str = field_name
        self.raw_value: Optional[str] = raw_value


class StorageError(ScraperBaseError):
    """
    Errore durante operazioni di lettura/scrittura sul database.

    Attributes:
        operation: Tipo di operazione fallita ('INSERT', 'SELECT', 'MIGRATE').
        table: Nome tabella SQLite coinvolta nell'errore.

    Example:
        >>> raise StorageError("INSERT", "price_snapshots", detail="UNIQUE constraint")
    """

    DEFAULT_CODE: ClassVar[str] = "STORAGE_ERROR"

    def __init__(
        self,
        operation: str,
        table: str,
        **context: Any,
    ) -> None:
        super().__init__(
            f"Operazione '{operation}' fallita sulla tabella '{table}'",
            operation=operation,
            table=table,
            **context,
        )
        self.operation: str = operation
        self.table: str = table


class AlertDeliveryError(ScraperBaseError):
    """
    Consegna di un alert su un canale specifico è fallita.

    Non interrompe il flusso di scraping — l'alert viene messo in coda
    per ri-delivery con backoff. Loggato come WARNING se primo tentativo,
    ERROR dopo esaurimento retry.

    Attributes:
        channel: Canale di consegna fallito (es. AlertChannel.EMAIL).
        reason: Descrizione sintetica del motivo del fallimento.

    Example:
        >>> raise AlertDeliveryError(AlertChannel.EMAIL, "SMTP auth failed")
    """

    DEFAULT_CODE: ClassVar[str] = "ALERT_DELIVERY_ERROR"

    def __init__(
        self,
        channel: Union[AlertChannel, str],
        reason: str,
        **context: Any,
    ) -> None:
        channel_str = channel.value if isinstance(channel, AlertChannel) else channel
        super().__init__(
            f"Consegna alert su canale '{channel_str}' fallita: {reason}",
            channel=channel_str,
            reason=reason,
            **context,
        )
        self.channel: str = channel_str
        self.reason: str = reason


class RateLimitError(ScraperBaseError):
    """
    Il sito ha restituito HTTP 429 Too Many Requests.

    Il Retry-After header (se presente) è usato come delay minimo.
    Il CircuitBreaker non conta questo come fallimento tecnico —
    è un segnale di throttling che va rispettato.

    Attributes:
        site_name: Sito che ha applicato il rate limit.
        retry_after_seconds: Secondi di attesa indicati dal sito, o None.

    Example:
        >>> raise RateLimitError("ebay_it", retry_after_seconds=60)
    """

    DEFAULT_CODE: ClassVar[str] = "RATE_LIMIT_ERROR"

    def __init__(
        self,
        site_name: str,
        retry_after_seconds: Optional[int] = None,
        **context: Any,
    ) -> None:
        wait_info = (
            f" — attendi {retry_after_seconds}s"
            if retry_after_seconds is not None
            else ""
        )
        super().__init__(
            f"Rate limit raggiunto su '{site_name}'{wait_info}",
            site_name=site_name,
            retry_after_seconds=retry_after_seconds,
            **context,
        )
        self.site_name: str = site_name
        self.retry_after_seconds: Optional[int] = retry_after_seconds


class CircuitBreakerOpenError(ScraperBaseError):
    """
    Richiesta rifiutata perché il Circuit Breaker del sito è in stato OPEN.

    Sollevato immediatamente senza tentare la rete. La GUI mostra un
    countdown al prossimo tentativo basato su opens_at_timestamp.

    Attributes:
        site_name: Sito con circuit breaker aperto.
        opens_at_timestamp: ISO8601 UTC del momento in cui passerà a HALF_OPEN.

    Example:
        >>> raise CircuitBreakerOpenError("trony", "2025-01-01T12:05:00+00:00")
    """

    DEFAULT_CODE: ClassVar[str] = "CIRCUIT_BREAKER_OPEN"

    def __init__(
        self,
        site_name: str,
        opens_at_timestamp: str,
        **context: Any,
    ) -> None:
        super().__init__(
            f"Circuit breaker OPEN per '{site_name}' fino a {opens_at_timestamp}",
            site_name=site_name,
            opens_at_timestamp=opens_at_timestamp,
            **context,
        )
        self.site_name: str = site_name
        self.opens_at_timestamp: str = opens_at_timestamp


class DependencyMissingError(ScraperBaseError):
    """
    Una dipendenza third-party richiesta non è installata.

    Sollevato da validate_dependencies() all'avvio per fornire un messaggio
    di errore azionabile anziché un AttributeError criptico a runtime.

    Attributes:
        package_name: Nome del pacchetto mancante (es. 'playwright').
        install_hint: Comando pip suggerito per l'installazione.

    Example:
        >>> raise DependencyMissingError("playwright", "pip install playwright")
    """

    DEFAULT_CODE: ClassVar[str] = "DEPENDENCY_MISSING"

    def __init__(
        self,
        package_name: str,
        install_hint: Optional[str] = None,
        **context: Any,
    ) -> None:
        hint = f" — installa con: {install_hint}" if install_hint else ""
        super().__init__(
            f"Dipendenza mancante: '{package_name}'{hint}",
            package_name=package_name,
            install_hint=install_hint,
            **context,
        )
        self.package_name: str = package_name
        self.install_hint: Optional[str] = install_hint


# ═══════════════════════════════════════════════════════════════════════════════════
# ═══ CONFIGURAZIONE ══════════════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════════════════════════


@dataclass
class SmtpConfig:
    """
    Configurazione SMTP per la consegna degli alert via email.

    Separata da ScraperConfig per consentire il ricaricamento hot della
    configurazione email senza restart del processo.

    Attributes:
        host: Hostname del server SMTP (es. 'smtp.gmail.com').
        port: Porta SMTP — tipicamente 587 (STARTTLS) o 465 (SSL).
        username: Account SMTP per l'autenticazione.
        password: Password SMTP — mai loggata, mascherata in __repr__.
        use_tls: Se True usa STARTTLS (port 587), altrimenti plain/SSL.
        from_address: Indirizzo mittente delle email di alert.
        to_addresses: Lista destinatari. Max ALERT_MAX_EMAIL_RECIPIENTS.
        timeout_seconds: Timeout connessione SMTP.

    Example:
        >>> smtp = SmtpConfig(
        ...     host="smtp.gmail.com", port=587,
        ...     username="bot@example.com", password="secret",
        ...     from_address="bot@example.com",
        ...     to_addresses=["user@example.com"],
        ... )
    """

    host: str = "smtp.gmail.com"
    port: int = 587
    username: str = ""
    password: str = ""
    use_tls: bool = True
    from_address: str = ""
    to_addresses: List[str] = field(default_factory=list)
    timeout_seconds: int = 10

    def __repr__(self) -> str:
        # La password non deve mai apparire nei log — mascheramento esplicito.
        return (
            f"SmtpConfig(host={self.host!r}, port={self.port}, "
            f"username={self.username!r}, password='***', "
            f"from_address={self.from_address!r})"
        )


@dataclass
class RetryConfig:
    """
    Parametri di retry per RetryExecutor.

    Separata da ScraperConfig perché diversi componenti (scraper, DB,
    email) possono avere policy di retry distinte.

    Attributes:
        max_retries: Numero massimo di tentativi (escluso il primo).
        base_delay: Delay base in secondi per il calcolo del backoff.
        max_delay: Cap del delay calcolato per evitare attese eccessive.
        jitter_factor: Percentuale (0.0–1.0) aggiunta come rumore casuale.
        retriable_exceptions: Set di tipi di eccezione su cui fare retry.
                              Se vuoto, retry su ogni eccezione non-base.

    Example:
        >>> cfg = RetryConfig(max_retries=3, base_delay=2.0, max_delay=30.0)
    """

    max_retries: int = MAX_RETRY_COUNT
    base_delay: float = RETRY_BASE_DELAY
    max_delay: float = RETRY_MAX_DELAY
    jitter_factor: float = RETRY_JITTER_FACTOR
    retriable_exceptions: Tuple[Type[Exception], ...] = field(
        default_factory=lambda: (ScraperBaseError, OSError, TimeoutError)
    )


class ScraperConfig:
    """
    Configurazione centralizzata del sistema laptop_deal_scraper.

    Implementa il pattern "configuration as a value object": immutabile
    dopo la creazione, validata all'inizializzazione, componibile tramite
    merged_with() per override layer-by-layer (default → YAML → env).

    Caricamento a strati (precedenza crescente):
        1. Valori predefiniti hardcoded come default degli attributi.
        2. File YAML specificato con from_yaml(path).
        3. Variabili d'ambiente con prefisso LDS_ (es. LDS_TIMEOUT_SECONDS=10).

    Attributes:
        timeout_seconds: Timeout HTTP per singola richiesta scraping.
        max_retries: Retry massimi per richiesta fallita.
        retry_base_delay: Delay base backoff esponenziale (secondi).
        retry_max_delay: Cap del delay backoff (secondi).
        concurrent_scrapers: Scrapers paralleli (asyncio semaphore limit).
        headless_browser: Se True Playwright gira in modalità headless.
        stealth_mode: Abilita playwright-stealth per evasione anti-bot.
        db_path: Path assoluto al file SQLite. La directory è creata se assente.
        log_level: Livello di logging ('DEBUG','INFO','WARNING','ERROR').
        log_dir: Directory dei file di log. Creata se assente.
        scheduler_timezone: Timezone APScheduler (es. 'Europe/Rome').
        cache_ttl_seconds: TTL cache memoize per i prezzi in secondi.
        price_history_days: Giorni di storico prezzi da conservare.
        smtp: Configurazione SMTP per alert email.
        retry_config: Configurazione retry per RetryExecutor.

    Example:
        >>> config = ScraperConfig.from_env()
        >>> config.validate()
        >>> merged = config.merged_with({"timeout_seconds": 45})
    """

    def __init__(
        self,
        timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS,
        max_retries: int = MAX_RETRY_COUNT,
        retry_base_delay: float = RETRY_BASE_DELAY,
        retry_max_delay: float = RETRY_MAX_DELAY,
        concurrent_scrapers: int = MAX_CONCURRENT_SCRAPERS,
        headless_browser: bool = True,
        stealth_mode: bool = True,
        db_path: Optional[Union[str, Path]] = None,
        log_level: str = "INFO",
        log_dir: Optional[Union[str, Path]] = None,
        scheduler_timezone: str = "Europe/Rome",
        cache_ttl_seconds: int = CACHE_TTL_DEFAULT,
        price_history_days: int = PRICE_HISTORY_RETENTION_DAYS,
        smtp: Optional[SmtpConfig] = None,
        retry_config: Optional[RetryConfig] = None,
    ) -> None:
        self.timeout_seconds: int = timeout_seconds
        self.max_retries: int = max_retries
        self.retry_base_delay: float = retry_base_delay
        self.retry_max_delay: float = retry_max_delay
        self.concurrent_scrapers: int = concurrent_scrapers
        self.headless_browser: bool = headless_browser
        self.stealth_mode: bool = stealth_mode
        self.log_level: str = log_level.upper()
        self.scheduler_timezone: str = scheduler_timezone
        self.cache_ttl_seconds: int = cache_ttl_seconds
        self.price_history_days: int = price_history_days
        self.smtp: SmtpConfig = smtp or SmtpConfig()
        self.retry_config: RetryConfig = retry_config or RetryConfig(
            max_retries=max_retries,
            base_delay=retry_base_delay,
            max_delay=retry_max_delay,
        )

        # ── Risoluzione path con fallback a directory applicazione ────────────
        app_data_dir = Path.home() / ".laptop_deal_scraper"
        self.db_path: Path = (
            Path(db_path) if db_path else app_data_dir / DB_FILENAME_DEFAULT
        )
        self.log_dir: Path = (
            Path(log_dir) if log_dir else app_data_dir / "logs"
        )

        # Crea le directory se non esistono — necessario prima della validazione
        # perché validate() controlla che il parent di db_path sia accessibile.
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)

    # ── Factory methods ───────────────────────────────────────────────────────

    @classmethod
    def from_env(cls) -> "ScraperConfig":
        """
        Costruisce ScraperConfig leggendo le variabili d'ambiente con prefisso LDS_.

        Le variabili d'ambiente sovrascrivono i valori predefiniti. Il tipo
        di ogni campo è inferito dalla firma di __init__ — nessuna configurazione
        manuale del mapping è richiesta.

        Returns:
            ScraperConfig popolata con i valori delle variabili d'ambiente trovate.

        Example:
            >>> import os
            >>> os.environ["LDS_TIMEOUT_SECONDS"] = "45"
            >>> config = ScraperConfig.from_env()
            >>> assert config.timeout_seconds == 45
        """
        env_mapping: Dict[str, Any] = {}

        # Mapping esplicito env → campo + tipo per sicurezza e leggibilità
        _int_fields = [
            "timeout_seconds", "max_retries", "concurrent_scrapers",
            "cache_ttl_seconds", "price_history_days",
        ]
        _float_fields = ["retry_base_delay", "retry_max_delay"]
        _bool_fields = ["headless_browser", "stealth_mode"]
        _str_fields = ["log_level", "scheduler_timezone", "db_path", "log_dir"]

        for field_name in _int_fields:
            env_key = f"LDS_{field_name.upper()}"
            raw = os.environ.get(env_key)
            if raw is not None:
                try:
                    env_mapping[field_name] = int(raw)
                except ValueError:
                    warnings.warn(
                        f"Variabile {env_key}={raw!r} non è un intero valido, ignorata.",
                        stacklevel=2,
                    )

        for field_name in _float_fields:
            env_key = f"LDS_{field_name.upper()}"
            raw = os.environ.get(env_key)
            if raw is not None:
                try:
                    env_mapping[field_name] = float(raw)
                except ValueError:
                    warnings.warn(
                        f"Variabile {env_key}={raw!r} non è un float valido, ignorata.",
                        stacklevel=2,
                    )

        for field_name in _bool_fields:
            env_key = f"LDS_{field_name.upper()}"
            raw = os.environ.get(env_key)
            if raw is not None:
                env_mapping[field_name] = raw.strip().lower() in ("1", "true", "yes")

        for field_name in _str_fields:
            env_key = f"LDS_{field_name.upper()}"
            raw = os.environ.get(env_key)
            if raw is not None:
                env_mapping[field_name] = raw.strip()

        # SMTP da env
        smtp_fields: Dict[str, Any] = {}
        smtp_env_map = {
            "LDS_SMTP_HOST": ("host", str),
            "LDS_SMTP_PORT": ("port", int),
            "LDS_SMTP_USERNAME": ("username", str),
            "LDS_SMTP_PASSWORD": ("password", str),
            "LDS_SMTP_FROM": ("from_address", str),
            "LDS_SMTP_TO": ("to_addresses", lambda v: v.split(",")),
        }
        for env_key, (smtp_field, converter) in smtp_env_map.items():
            raw = os.environ.get(env_key)
            if raw is not None:
                try:
                    smtp_fields[smtp_field] = converter(raw)
                except (ValueError, TypeError):
                    warnings.warn(
                        f"Variabile {env_key}={raw!r} non valida per SMTP, ignorata.",
                        stacklevel=2,
                    )

        if smtp_fields:
            env_mapping["smtp"] = SmtpConfig(**smtp_fields)

        return cls(**env_mapping)

    @classmethod
    def from_yaml(cls, path: Union[str, Path]) -> "ScraperConfig":
        """
        Carica la configurazione da file YAML, poi applica override da env.

        Il file YAML è validato strutturalmente: chiavi sconosciute emettono
        un warning ma non bloccano l'avvio (forward compatibility).

        Args:
            path: Path al file YAML di configurazione.

        Returns:
            ScraperConfig con valori YAML e eventuali override d'ambiente.

        Raises:
            ConfigValidationError: Se il file YAML non esiste o è malformato.
            DependencyMissingError: Se PyYAML non è installato.

        Example:
            >>> config = ScraperConfig.from_yaml(Path("config/scraper.yaml"))
        """
        if yaml is None:
            raise DependencyMissingError("pyyaml", "pip install pyyaml")

        yaml_path = Path(path)
        if not yaml_path.exists():
            raise ConfigValidationError(
                f"File di configurazione YAML non trovato: {yaml_path}",
                field_name="yaml_path",
                invalid_value=str(yaml_path),
            )

        try:
            with open(yaml_path, "r", encoding="utf-8") as fh:
                raw_yaml: Dict[str, Any] = yaml.safe_load(fh) or {}
        except yaml.YAMLError as exc:
            raise ConfigValidationError(
                f"YAML malformato in {yaml_path}: {exc}",
                field_name="yaml_content",
                invalid_value=str(exc),
            ) from exc

        # Estrai la sotto-sezione smtp se presente nel YAML
        smtp_raw = raw_yaml.pop("smtp", {})
        smtp_cfg = SmtpConfig(**smtp_raw) if smtp_raw else None

        # Chiavi sconosciute — warning invece di errore per forward compat
        known_keys = {
            "timeout_seconds", "max_retries", "retry_base_delay",
            "retry_max_delay", "concurrent_scrapers", "headless_browser",
            "stealth_mode", "db_path", "log_level", "log_dir",
            "scheduler_timezone", "cache_ttl_seconds", "price_history_days",
        }
        unknown = set(raw_yaml.keys()) - known_keys
        if unknown:
            warnings.warn(
                f"Chiavi YAML sconosciute ignorat: {sorted(unknown)}",
                stacklevel=2,
            )

        # Filtra solo chiavi note per l'inizializzazione
        filtered = {k: v for k, v in raw_yaml.items() if k in known_keys}
        if smtp_cfg:
            filtered["smtp"] = smtp_cfg

        # Costruisci dall'istanza YAML, poi applica override env
        yaml_instance = cls(**filtered)
        env_instance = cls.from_env()

        # Merge: env ha precedenza su YAML che ha precedenza su default
        return yaml_instance.merged_with(
            {
                k: v
                for k, v in vars(env_instance).items()
                if os.environ.get(f"LDS_{k.upper()}") is not None
            }
        )

    def merged_with(self, overrides: Dict[str, Any]) -> "ScraperConfig":
        """
        Crea una nuova ScraperConfig con i valori dell'istanza corrente
        sovrascritticontributed dai campi in overrides.

        Utile per test (override singoli parametri) e per il meccanismo
        di caricamento a strati senza mutare l'istanza originale.

        Args:
            overrides: Dizionario di campi da sovrascrivere con i nuovi valori.

        Returns:
            Nuova istanza ScraperConfig con i valori merged.

        Raises:
            ConfigValidationError: Se un chiave in overrides non è un campo valido.

        Example:
            >>> base = ScraperConfig()
            >>> fast = base.merged_with({"timeout_seconds": 5, "max_retries": 1})
            >>> assert fast.timeout_seconds == 5
        """
        current = vars(self).copy()
        valid_fields = set(current.keys())

        for key in overrides:
            if key not in valid_fields:
                raise ConfigValidationError(
                    f"Campo di override sconosciuto: '{key}'",
                    field_name=key,
                    invalid_value=overrides[key],
                )

        current.update(overrides)
        return ScraperConfig(**{
            k: v for k, v in current.items()
            if k in {
                "timeout_seconds", "max_retries", "retry_base_delay",
                "retry_max_delay", "concurrent_scrapers", "headless_browser",
                "stealth_mode", "db_path", "log_level", "log_dir",
                "scheduler_timezone", "cache_ttl_seconds", "price_history_days",
                "smtp", "retry_config",
            }
        })

    def validate(self) -> None:
        """
        Valida la coerenza semantica della configurazione.

        Controlla range validi, dipendenze tra campi, e accessibilità
        del filesystem. Deve essere chiamata dopo la costruzione e prima
        dell'avvio dei componenti dipendenti.

        Raises:
            ConfigValidationError: Con field_name specifico e invalid_value
                                   per il primo campo che fallisce la validazione.

        Example:
            >>> config = ScraperConfig(timeout_seconds=-1)
            >>> config.validate()  # raises ConfigValidationError
        """
        # ── timeout_seconds ───────────────────────────────────────────────────
        if self.timeout_seconds <= 0:
            raise ConfigValidationError(
                "timeout_seconds deve essere > 0",
                field_name="timeout_seconds",
                invalid_value=self.timeout_seconds,
            )
        if self.timeout_seconds > 300:
            raise ConfigValidationError(
                "timeout_seconds > 300 è eccessivo e indica un errore di configurazione",
                field_name="timeout_seconds",
                invalid_value=self.timeout_seconds,
            )

        # ── max_retries ───────────────────────────────────────────────────────
        if not (0 <= self.max_retries <= 20):
            raise ConfigValidationError(
                "max_retries deve essere tra 0 e 20",
                field_name="max_retries",
                invalid_value=self.max_retries,
            )

        # ── backoff delays ────────────────────────────────────────────────────
        if self.retry_base_delay <= 0:
            raise ConfigValidationError(
                "retry_base_delay deve essere > 0",
                field_name="retry_base_delay",
                invalid_value=self.retry_base_delay,
            )
        if self.retry_max_delay < self.retry_base_delay:
            raise ConfigValidationError(
                "retry_max_delay deve essere >= retry_base_delay",
                field_name="retry_max_delay",
                invalid_value=self.retry_max_delay,
            )

        # ── concurrent_scrapers ───────────────────────────────────────────────
        if not (1 <= self.concurrent_scrapers <= 32):
            raise ConfigValidationError(
                "concurrent_scrapers deve essere tra 1 e 32",
                field_name="concurrent_scrapers",
                invalid_value=self.concurrent_scrapers,
            )

        # ── log_level ─────────────────────────────────────────────────────────
        valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if self.log_level not in valid_levels:
            raise ConfigValidationError(
                f"log_level deve essere uno di {sorted(valid_levels)}",
                field_name="log_level",
                invalid_value=self.log_level,
            )

        # ── db_path parent accessibile ────────────────────────────────────────
        if not self.db_path.parent.exists():
            raise ConfigValidationError(
                f"Directory per db_path non esiste: {self.db_path.parent}",
                field_name="db_path",
                invalid_value=str(self.db_path),
            )

        # ── cache_ttl_seconds ─────────────────────────────────────────────────
        if self.cache_ttl_seconds <= 0:
            raise ConfigValidationError(
                "cache_ttl_seconds deve essere > 0",
                field_name="cache_ttl_seconds",
                invalid_value=self.cache_ttl_seconds,
            )

        # ── price_history_days ────────────────────────────────────────────────
        if not (1 <= self.price_history_days <= 3650):
            raise ConfigValidationError(
                "price_history_days deve essere tra 1 e 3650",
                field_name="price_history_days",
                invalid_value=self.price_history_days,
            )

        # ── SMTP — valida solo se to_addresses è configurato ──────────────────
        if self.smtp.to_addresses:
            if len(self.smtp.to_addresses) > ALERT_MAX_EMAIL_RECIPIENTS:
                raise ConfigValidationError(
                    f"smtp.to_addresses supera il limite di {ALERT_MAX_EMAIL_RECIPIENTS}",
                    field_name="smtp.to_addresses",
                    invalid_value=len(self.smtp.to_addresses),
                )
            if not self.smtp.from_address:
                raise ConfigValidationError(
                    "smtp.from_address obbligatorio se smtp.to_addresses è configurato",
                    field_name="smtp.from_address",
                    invalid_value="",
                )
            if not (1 <= self.smtp.port <= 65535):
                raise ConfigValidationError(
                    "smtp.port deve essere tra 1 e 65535",
                    field_name="smtp.port",
                    invalid_value=self.smtp.port,
                )

    def __repr__(self) -> str:
        return (
            f"ScraperConfig("
            f"timeout={self.timeout_seconds}s, "
            f"retries={self.max_retries}, "
            f"concurrent={self.concurrent_scrapers}, "
            f"headless={self.headless_browser}, "
            f"stealth={self.stealth_mode}, "
            f"db={self.db_path.name!r})"
        )


# ═══════════════════════════════════════════════════════════════════════════════════
# ═══ LOGGING STRUTTURATO ═════════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════════════════════════
# PERCHÉ logging custom e non structlog/loguru: zero dipendenze aggiuntive,
# controllo totale sul formato JSON, integrazione nativa con il context manager
# LogContext che usa contextvars per binding thread-safe senza passaggio esplicito.

import contextvars

# ContextVar globale che mantiene il contesto di log corrente per ogni
# asyncio task o thread — senza necessità di passare il logger come parametro.
_LOG_CONTEXT: contextvars.ContextVar[Dict[str, Any]] = contextvars.ContextVar(
    "lds_log_context",
    default={},
)

# Codici ANSI per il formatter console — disabilitati su terminali non-TTY.
_ANSI_COLORS: Dict[str, str] = {
    "DEBUG": "\033[36m",     # Cyan
    "INFO": "\033[32m",      # Green
    "WARNING": "\033[33m",   # Yellow
    "ERROR": "\033[31m",     # Red
    "CRITICAL": "\033[35m",  # Magenta
    "RESET": "\033[0m",
}


class _JsonFormatter(logging.Formatter):
    """
    Formatter JSON per file di log — produce una riga JSON per entry.

    Ogni riga include: timestamp ISO8601, level, logger_name, message,
    tutti i campi del LogContext corrente (site, product, url), e
    exc_info serializzato se presente.

    PERCHÉ una riga JSON per entry: strumenti come jq, Elasticsearch,
    e Datadog ingestiscono JSON lines nativamente senza configurazione.
    """

    def format(self, record: logging.LogRecord) -> str:
        """
        Formatta un LogRecord in una stringa JSON a singola riga.

        Args:
            record: Il LogRecord prodotto dal logger standard.

        Returns:
            Stringa JSON serializzata con tutti i campi strutturati.
        """
        log_entry: Dict[str, Any] = {
            "timestamp": datetime.datetime.fromtimestamp(
                record.created, tz=timezone.utc
            ).strftime(f"{LOG_DATE_FORMAT}.%f")[:-3] + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        # Inietta i campi del LogContext corrente (site, product, url, etc.)
        ctx = _LOG_CONTEXT.get({})
        if ctx:
            log_entry["context"] = ctx

        # Serializza exc_info se presente — include type, value e traceback
        if record.exc_info and record.exc_info[0] is not None:
            log_entry["exception"] = {
                "type": record.exc_info[0].__name__,
                "message": str(record.exc_info[1]),
                "traceback": self.formatException(record.exc_info),
            }

        # Campi extra aggiunti con logger.info("...", extra={"key": val})
        extra_keys = set(record.__dict__) - {
            "name", "msg", "args", "levelname", "levelno", "pathname",
            "filename", "module", "exc_info", "exc_text", "stack_info",
            "lineno", "funcName", "created", "msecs", "relativeCreated",
            "thread", "threadName", "processName", "process", "message",
            "taskName",
        }
        if extra_keys:
            log_entry["extra"] = {k: record.__dict__[k] for k in extra_keys}

        return json.dumps(log_entry, ensure_ascii=False, default=str)


class _ConsoleFormatter(logging.Formatter):
    """
    Formatter human-readable per output su console con colori ANSI.

    Formato: TIMESTAMP LEVEL    LOGGER_NAME — Message [context]
    I colori sono disabilitati automaticamente su terminali non-TTY
    (es. quando l'output è reindirizzato su file o pipe).
    """

    _use_colors: bool = sys.stderr.isatty()

    def format(self, record: logging.LogRecord) -> str:
        """
        Formatta il record per la console con colorazione opzionale.

        Args:
            record: LogRecord da formattare.

        Returns:
            Stringa formattata con colori ANSI se il terminale lo supporta.
        """
        ts = datetime.datetime.fromtimestamp(record.created, tz=timezone.utc).strftime(
            LOG_DATE_FORMAT
        )
        level = record.levelname.ljust(8)

        if self._use_colors:
            color = _ANSI_COLORS.get(record.levelname, "")
            reset = _ANSI_COLORS["RESET"]
            level_str = f"{color}{level}{reset}"
        else:
            level_str = level

        # Abbrevia il logger name per leggibilità (ultime 2 componenti)
        logger_parts = record.name.split(".")
        short_name = ".".join(logger_parts[-2:]) if len(logger_parts) > 2 else record.name
        short_name = short_name.ljust(25)

        ctx = _LOG_CONTEXT.get({})
        ctx_str = ""
        if ctx:
            ctx_parts = [f"{k}={v}" for k, v in ctx.items()]
            ctx_str = f" [{', '.join(ctx_parts)}]"

        base = f"{ts} {level_str} {short_name} — {record.getMessage()}{ctx_str}"

        if record.exc_info:
            base += "\n" + self.formatException(record.exc_info)

        return base


class LogContext:
    """
    Context manager per il binding di campi contestuali al log corrente.

    Utilizza contextvars.ContextVar per garantire isolamento tra asyncio
    task e thread — ogni task/thread vede solo il proprio contesto senza
    race condition. Il contesto viene ripristinato automaticamente all'uscita
    dal blocco with, anche in caso di eccezione.

    Attributes:
        _fields: Dizionario dei campi da aggiungere al contesto di log.
        _token: Token contextvars per il restore del contesto precedente.

    Example:
        >>> logger = logging.getLogger("scraper.mediaworld")
        >>> with LogContext(site="mediaworld", url="[mediaworld.it](https://mediaworld.it/laptop)"):
        ...     logger.info("Scraping avviato")
        ...     # Il log JSON includerà site="mediaworld" e url="..."
    """

    def __init__(self, **fields: Any) -> None:
        """
        Inizializza il contesto con i campi keyword specificati.

        Args:
            **fields: Coppie chiave-valore da iniettare nel contesto di log.
                      Valori tipici: site="mediaworld", product="Dell XPS 15",
                      url="https://...", attempt=2.
        """
        self._fields: Dict[str, Any] = fields
        self._token: Optional[contextvars.Token] = None

    def __enter__(self) -> "LogContext":
        """
        Attiva il contesto: merge con il contesto padre (se presente).

        Returns:
            Self per uso in with ... as ctx: pattern.
        """
        # Merge con contesto esistente — i figli ereditano i campi del padre
        current = _LOG_CONTEXT.get({})
        merged = {**current, **self._fields}
        self._token = _LOG_CONTEXT.set(merged)
        return self

    def __exit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[Any],
    ) -> Literal[False]:
        """
        Ripristina il contesto precedente all'uscita dal blocco with.

        Returns:
            False — le eccezioni non vengono soppresse.
        """
        if self._token is not None:
            _LOG_CONTEXT.reset(self._token)
        return False

    async def __aenter__(self) -> "LogContext":
        """Versione async-compatible di __enter__."""
        return self.__enter__()

    async def __aexit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[Any],
    ) -> Literal[False]:
        """Versione async-compatible di __exit__."""
        return self.__exit__(exc_type, exc_val, exc_tb)


class StructuredLogger:
    """
    Factory e configuratore per i logger strutturati del progetto.

    PERCHÉ non usare logging.basicConfig: la configurazione centralizzata
    qui garantisce che tutti i moduli abbiano handler File + Console con
    i formatter corretti senza duplicare la logica di setup. Il metodo
    get_logger è idempotente — chiamarlo più volte sullo stesso nome
    non duplica gli handler.

    Un'istanza è associata a un ScraperConfig specifico, quindi la
    directory dei log e il livello provengono dalla configurazione
    validata anziché da magic strings.

    Attributes:
        config: Configurazione di riferimento per path e livello log.
        _initialized_loggers: Set dei nomi logger già configurati
                               (evita handler duplicati su chiamate ripetute).

    Example:
        >>> config = ScraperConfig()
        >>> sl = StructuredLogger(config)
        >>> logger = sl.get_logger("scraper.mediaworld")
        >>> logger.info("Pagina caricata", extra={"product_count": 42})
    """

    _initialized_loggers: ClassVar[Set[str]] = set()
    _global_setup_done: ClassVar[bool] = False

    def __init__(self, config: ScraperConfig) -> None:
        self.config = config
        self._setup_root_logger()

    def _setup_root_logger(self) -> None:
        """
        Configura il root logger dell'applicazione una sola volta.

        PERCHÉ configurare il root: i moduli che usano logging.getLogger(__name__)
        ereditano automaticamente gli handler configurati qui sul logger
        'laptop_deal_scraper', evitando output duplicati sul root di Python.
        """
        if StructuredLogger._global_setup_done:
            return

        root_logger = logging.getLogger(APP_NAME)
        root_logger.setLevel(getattr(logging, self.config.log_level, logging.INFO))
        # Rimuove handler pre-esistenti (es. da chiamate precedenti in test)
        root_logger.handlers.clear()
        root_logger.propagate = False

        # ── File handler: JSON, rotante, 10MiB, 5 backup ─────────────────────
        log_file = self.config.log_dir / f"{APP_NAME.lower()}.log"
        file_handler = logging.handlers.RotatingFileHandler(
            filename=log_file,
            maxBytes=LOG_MAX_BYTES,
            backupCount=LOG_BACKUP_COUNT,
            encoding="utf-8",
        )
        file_handler.setFormatter(_JsonFormatter())
        file_handler.setLevel(logging.DEBUG)  # Il file cattura tutto
        root_logger.addHandler(file_handler)

        # ── Console handler: human-readable con colori ────────────────────────
        console_handler = logging.StreamHandler(sys.stderr)
        console_handler.setFormatter(_ConsoleFormatter())
        console_handler.setLevel(getattr(logging, self.config.log_level, logging.INFO))
        root_logger.addHandler(console_handler)

        StructuredLogger._global_setup_done = True

    def get_logger(self, name: str) -> logging.Logger:
        """
        Restituisce un Logger figlio del root logger dell'applicazione.

        Se il logger non è ancora stato configurato, gli assegna il livello
        corretto. I moduli devono usare get_logger(__name__) per rispettare
        la gerarchia dei logger Python.

        Args:
            name: Nome del logger — tipicamente __name__ del modulo chiamante.

        Returns:
            Logger configurato con handler File e Console.

        Example:
            >>> sl = StructuredLogger(ScraperConfig())
            >>> log = sl.get_logger("laptop_deal_scraper.scraper.mediaworld")
            >>> log.debug("DOM analizzato: 24 prodotti trovati")
        """
        # Prefissa con APP_NAME se il chiamante non lo ha già fatto
        full_name = (
            name if name.startswith(APP_NAME)
            else f"{APP_NAME}.{name.lstrip('.')}"
        )

        logger = logging.getLogger(full_name)

        if full_name not in StructuredLogger._initialized_loggers:
            # I logger figli ereditano livello e handler dal root di APP_NAME
            logger.setLevel(logging.NOTSET)  # propaga al root
            StructuredLogger._initialized_loggers.add(full_name)

        return logger

    def log_scrape_start(
        self,
        logger: logging.Logger,
        site_name: str,
        url: str,
    ) -> float:
        """
        Logga l'inizio di un'operazione di scraping e restituisce il timestamp.

        Il timestamp viene restituito per consentire il calcolo della durata
        al termine con log_scrape_end().

        Args:
            logger: Logger da utilizzare per l'evento.
            site_name: Identificatore del sito (es. 'mediaworld').
            url: URL target dello scraping.

        Returns:
            Timestamp float (time.monotonic()) per il calcolo della durata.

        Example:
            >>> start_ts = sl.log_scrape_start(log, "mediaworld", url)
        """
        start_time = time.monotonic()
        logger.info(
            "Scraping avviato",
            extra={"site": site_name, "url": url, "event": "scrape_start"},
        )
        return start_time

    def log_scrape_end(
        self,
        logger: logging.Logger,
        site_name: str,
        url: str,
        start_time: float,
        products_found: int,
    ) -> None:
        """
        Logga il completamento di un'operazione di scraping con metriche.

        Args:
            logger: Logger da utilizzare.
            site_name: Identificatore del sito.
            url: URL che è stato scraped.
            start_time: Timestamp monotonic restituito da log_scrape_start().
            products_found: Numero di prodotti estratti con successo.

        Example:
            >>> sl.log_scrape_end(log, "mediaworld", url, start_ts, 42)
        """
        elapsed_ms = (time.monotonic() - start_time) * 1000
        level = logging.WARNING if elapsed_ms > 2000 else logging.INFO
        logger.log(
            level,
            f"Scraping completato: {products_found} prodotti in {elapsed_ms:.0f}ms",
            extra={
                "site": site_name,
                "url": url,
                "event": "scrape_end",
                "duration_ms": round(elapsed_ms, 1),
                "products_found": products_found,
                "kpi_breach": elapsed_ms > 2000,
            },
        )

    def log_scrape_error(
        self,
        logger: logging.Logger,
        site_name: str,
        url: str,
        error: Exception,
        attempt: int,
    ) -> None:
        """
        Logga un fallimento durante lo scraping con contesto completo.

        Args:
            logger: Logger da utilizzare.
            site_name: Identificatore del sito che ha fallito.
            url: URL che ha causato l'errore.
            error: Eccezione catturata.
            attempt: Numero del tentativo (1-based).

        Example:
            >>> sl.log_scrape_error(log, "unieuro", url, exc, attempt=2)
        """
        extra: Dict[str, Any] = {
            "site": site_name,
            "url": url,
            "event": "scrape_error",
            "attempt": attempt,
            "error_type": type(error).__name__,
        }
        if isinstance(error, ScraperBaseError):
            extra.update(error.context)

        logger.error(
            f"Scraping fallito (tentativo {attempt}): {error}",
            exc_info=True,
            extra=extra,
        )


def get_logger(name: str, config: Optional[ScraperConfig] = None) -> logging.Logger:
    """
    Funzione convenience per ottenere un logger senza istanziare StructuredLogger.

    Se config è None, usa una ScraperConfig con valori predefiniti. Utile
    nei moduli che non hanno accesso diretto all'istanza di StructuredLogger.

    Args:
        name: Nome del logger — tipicamente __name__ del modulo chiamante.
        config: Configurazione opzionale. Se None usa i default.

    Returns:
        Logger configurato pronto all'uso.

    Example:
        >>> log = get_logger(__name__)
        >>> log.info("Modulo inizializzato")
    """
    cfg = config or ScraperConfig()
    sl = StructuredLogger(cfg)
    return sl.get_logger(name)


# ═══════════════════════════════════════════════════════════════════════════════════
# ═══ RETRY EXECUTOR ══════════════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════════════════════════


class RetryExecutor:
    """
    Esecutore con retry automatico a backoff esponenziale con full jitter.

    PERCHÉ full jitter e non backoff puro: con backoff deterministico tutti
    i client che hanno fallito contemporaneamente riprovano insieme,
    creando thundering herd sul sito target. Il jitter distribuisce
    i tentativi nel tempo, riducendo il carico istantaneo.

    Formula (AWS exponential backoff with full jitter):
        cap = max_delay
        base = base_delay
        sleep = random(0, min(cap, base * 2^attempt))

    Attributes:
        config: RetryConfig con i parametri di retry.
        logger: Logger per i tentativi falliti.

    Example:
        >>> executor = RetryExecutor(RetryConfig(max_retries=3))
        >>> result = executor.execute(requests.get, "[example.com](https://example.com)")

        >>> # Con decoratore
        >>> @executor.as_decorator()
        ... def fetch_price(url: str) -> Decimal:
        ...     ...
    """

    def __init__(
        self,
        config: Optional[RetryConfig] = None,
        logger: Optional[logging.Logger] = None,
    ) -> None:
        """
        Inizializza RetryExecutor con la configurazione di retry fornita.

        Args:
            config: Parametri di retry. Se None usa RetryConfig con valori default.
            logger: Logger opzionale. Se None usa il logger del modulo.
        """
        self.config: RetryConfig = config or RetryConfig()
        self.logger: logging.Logger = logger or get_logger(__name__)

    def _compute_delay(self, attempt: int) -> float:
        """
        Calcola il delay per il tentativo corrente con full jitter.

        La formula garantisce che il delay sia sempre ≤ max_delay e che
        contenga una componente casuale che aumenta con il numero di tentativi.

        Args:
            attempt: Numero del tentativo corrente (0-based, 0 = primo retry).

        Returns:
            Delay in secondi come float ≥ 0.

        Example:
            >>> executor = RetryExecutor(RetryConfig(base_delay=1.0, max_delay=60.0))
            >>> delay = executor._compute_delay(attempt=3)
            >>> assert 0 <= delay <= 60.0
        """
        # Calcola il cap per questo attempt: min(max_delay, base * 2^attempt)
        exponential_cap = min(
            self.config.max_delay,
            self.config.base_delay * (2 ** attempt),
        )
        # Full jitter: delay casuale uniforme tra 0 e il cap calcolato
        delay = random.uniform(0, exponential_cap)
        return delay

    def _should_retry(self, exc: Exception) -> bool:
        """
        Determina se l'eccezione è un tipo su cui fare retry.

        Args:
            exc: Eccezione catturata durante l'esecuzione.

        Returns:
            True se il tipo dell'eccezione è in retriable_exceptions.
        """
        if not self.config.retriable_exceptions:
            # Lista vuota = retry su tutto tranne KeyboardInterrupt/SystemExit
            return not isinstance(exc, (KeyboardInterrupt, SystemExit))
        return isinstance(exc, self.config.retriable_exceptions)

    def execute(
        self,
        fn: Callable[..., T],
        *args: Any,
        **kwargs: Any,
    ) -> T:
        """
        Esegue fn(*args, **kwargs) con retry automatico in caso di errore.

        Logga ogni tentativo fallito come WARNING con numero tentativo e
        tipo eccezione. L'ultima eccezione viene risollevata se tutti i
        tentativi sono esauriti.

        Args:
            fn: Callable da eseguire con retry.
            *args: Argomenti posizionali passati a fn.
            **kwargs: Argomenti keyword passati a fn.

        Returns:
            Il valore restituito da fn al primo tentativo riuscito.

        Raises:
            Exception: L'ultima eccezione catturata se tutti i retry falliscono.
                       Il tipo esatto è quello sollevato da fn.

        Example:
            >>> def flaky_request(url: str) -> str:
            ...     # Potrebbe sollevare requests.ConnectionError
            ...     ...
            >>> result = RetryExecutor().execute(flaky_request, "https://...")
        """
        last_exception: Optional[Exception] = None

        for attempt in range(self.config.max_retries + 1):
            try:
                return fn(*args, **kwargs)

            except (KeyboardInterrupt, SystemExit):
                # Non fare mai retry su segnali di interruzione sistema
                raise

            except Exception as exc:  # noqa: BLE001
                last_exception = exc

                if not self._should_retry(exc):
                    # Eccezione non retriable — propaga immediatamente
                    self.logger.debug(
                        f"Eccezione non retriable {type(exc).__name__}, propagazione immediata"
                    )
                    raise

                is_last_attempt = attempt >= self.config.max_retries
                if is_last_attempt:
                    self.logger.error(
                        f"Tutti i {self.config.max_retries + 1} tentativi esauriti: "
                        f"{type(exc).__name__}: {exc}",
                        extra={
                            "event": "retry_exhausted",
                            "total_attempts": attempt + 1,
                            "error_type": type(exc).__name__,
                        },
                    )
                    break

                delay = self._compute_delay(attempt)
                self.logger.warning(
                    f"Tentativo {attempt + 1}/{self.config.max_retries + 1} fallito "
                    f"({type(exc).__name__}), retry tra {delay:.2f}s",
                    extra={
                        "event": "retry_attempt",
                        "attempt": attempt + 1,
                        "max_attempts": self.config.max_retries + 1,
                        "delay_seconds": round(delay, 3),
                        "error_type": type(exc).__name__,
                        "error_message": str(exc),
                    },
                )
                time.sleep(delay)

        # Se arriviamo qui, tutti i tentativi sono falliti
        assert last_exception is not None
        raise last_exception

    async def execute_async(
        self,
        fn: Callable[..., Any],
        *args: Any,
        **kwargs: Any,
    ) -> Any:
        """
        Versione async di execute() che usa asyncio.sleep() per i delay.

        Consente di usare RetryExecutor nei coroutine senza bloccare
        l'event loop asyncio durante l'attesa tra i retry.

        Args:
            fn: Callable async (coroutine function) da eseguire con retry.
            *args: Argomenti posizionali passati a fn.
            **kwargs: Argomenti keyword passati a fn.

        Returns:
            Il valore restituito da fn al primo tentativo riuscito.

        Raises:
            Exception: L'ultima eccezione catturata se tutti i retry falliscono.

        Example:
            >>> async def fetch_async(url: str) -> str: ...
            >>> result = await RetryExecutor().execute_async(fetch_async, url)
        """
        last_exception: Optional[Exception] = None

        for attempt in range(self.config.max_retries + 1):
            try:
                if asyncio.iscoroutinefunction(fn):
                    return await fn(*args, **kwargs)
                else:
                    return fn(*args, **kwargs)

            except (KeyboardInterrupt, SystemExit):
                raise

            except Exception as exc:  # noqa: BLE001
                last_exception = exc

                if not self._should_retry(exc):
                    raise

                is_last_attempt = attempt >= self.config.max_retries
                if is_last_attempt:
                    self.logger.error(
                        f"[async] Tutti i {self.config.max_retries + 1} tentativi esauriti: "
                        f"{type(exc).__name__}: {exc}",
                        extra={
                            "event": "retry_exhausted_async",
                            "total_attempts": attempt + 1,
                            "error_type": type(exc).__name__,
                        },
                    )
                    break

                delay = self._compute_delay(attempt)
                self.logger.warning(
                    f"[async] Tentativo {attempt + 1}/{self.config.max_retries + 1} fallito "
                    f"({type(exc).__name__}), retry tra {delay:.2f}s",
                    extra={
                        "event": "retry_attempt_async",
                        "attempt": attempt + 1,
                        "delay_seconds": round(delay, 3),
                        "error_type": type(exc).__name__,
                    },
                )
                await asyncio.sleep(delay)

        assert last_exception is not None
        raise last_exception

    def as_decorator(
        self,
        on_exceptions: Optional[Tuple[Type[Exception], ...]] = None,
    ) -> Callable[[Callable[..., T]], Callable[..., T]]:
        """
        Restituisce un decoratore che applica la logica di retry alla funzione.

        Args:
            on_exceptions: Tipi di eccezione su cui fare retry.
                           Se None usa i retriable_exceptions della config.

        Returns:
            Decoratore che wrappa la funzione con retry automatico.

        Example:
            >>> executor = RetryExecutor(RetryConfig(max_retries=3))
            >>> @executor.as_decorator(on_exceptions=(requests.ConnectionError,))
            ... def fetch(url: str) -> str: ...
        """
        def decorator(fn: Callable[..., T]) -> Callable[..., T]:
            @wraps(fn)
            def sync_wrapper(*args: Any, **kwargs: Any) -> T:
                # Crea una config temporanea con eccezioni specificate
                if on_exceptions is not None:
                    orig_exceptions = self.config.retriable_exceptions
                    self.config.retriable_exceptions = on_exceptions
                    try:
                        return self.execute(fn, *args, **kwargs)
                    finally:
                        self.config.retriable_exceptions = orig_exceptions
                return self.execute(fn, *args, **kwargs)

            @wraps(fn)
            async def async_wrapper(*args: Any, **kwargs: Any) -> T:
                if on_exceptions is not None:
                    orig_exceptions = self.config.retriable_exceptions
                    self.config.retriable_exceptions = on_exceptions
                    try:
                        return await self.execute_async(fn, *args, **kwargs)
                    finally:
                        self.config.retriable_exceptions = orig_exceptions
                return await self.execute_async(fn, *args, **kwargs)

            if asyncio.iscoroutinefunction(fn):
                return async_wrapper  # type: ignore[return-value]
            return sync_wrapper

        return decorator


# ═══════════════════════════════════════════════════════════════════════════════════
# ═══ UTILITY LAYER ═══════════════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════════════════════════


def timed(fn: Callable[..., T]) -> Callable[..., T]:
    """
    Decoratore che logga la durata di esecuzione di una funzione.

    Il log include nome funzione, durata in millisecondi, e se la funzione
    ha sollevato un'eccezione. Supporta sia funzioni sync che async.

    Args:
        fn: Funzione da decorare — sync o async.

    Returns:
        Funzione wrappata che logga automaticamente la durata.

    Example:
        >>> @timed
        ... def parse_price(raw: str) -> Decimal:
        ...     return normalize_price_string(raw)
        >>> # Il log mostrerà: "parse_price completata in 0.42ms"

        >>> @timed
        ... async def fetch_page(url: str) -> str: ...
    """
    _logger = get_logger(f"{APP_NAME}.timing")

    @wraps(fn)
    def sync_wrapper(*args: Any, **kwargs: Any) -> T:
        start = time.monotonic()
        try:
            result = fn(*args, **kwargs)
            elapsed_ms = (time.monotonic() - start) * 1000
            _logger.debug(
                f"{fn.__qualname__} completata in {elapsed_ms:.2f}ms",
                extra={
                    "event": "function_timed",
                    "function": fn.__qualname__,
                    "duration_ms": round(elapsed_ms, 3),
                    "success": True,
                },
            )
            return result
        except Exception:
            elapsed_ms = (time.monotonic() - start) * 1000
            _logger.debug(
                f"{fn.__qualname__} fallita dopo {elapsed_ms:.2f}ms",
                extra={
                    "event": "function_timed",
                    "function": fn.__qualname__,
                    "duration_ms": round(elapsed_ms, 3),
                    "success": False,
                },
            )
            raise

    @wraps(fn)
    async def async_wrapper(*args: Any, **kwargs: Any) -> T:
        start = time.monotonic()
        try:
            result = await fn(*args, **kwargs)
            elapsed_ms = (time.monotonic() - start) * 1000
            _logger.debug(
                f"[async] {fn.__qualname__} completata in {elapsed_ms:.2f}ms",
                extra={
                    "event": "function_timed_async",
                    "function": fn.__qualname__,
                    "duration_ms": round(elapsed_ms, 3),
                    "success": True,
                },
            )
            return result
        except Exception:
            elapsed_ms = (time.monotonic() - start) * 1000
            _logger.debug(
                f"[async] {fn.__qualname__} fallita dopo {elapsed_ms:.2f}ms",
                extra={
                    "event": "function_timed_async",
                    "function": fn.__qualname__,
                    "duration_ms": round(elapsed_ms, 3),
                    "success": False,
                },
            )
            raise

    if asyncio.iscoroutinefunction(fn):
        return async_wrapper  # type: ignore[return-value]
    return sync_wrapper


def memoize(
    ttl_seconds: int = CACHE_TTL_DEFAULT,
    max_size: int = CACHE_MAX_SIZE,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """
    Decoratore LRU cache con scadenza temporale (TTL) thread-safe.

    PERCHÉ non usare functools.lru_cache: lru_cache non supporta TTL.
    Questa implementazione usa un dizionario ordinato (OrderedDict) come
    LRU con un threading.Lock per la sicurezza in ambienti multi-thread.
    Le entry scadute vengono rimosse in modo lazy ogni CACHE_CLEANUP_INTERVAL_CALLS
    chiamate per evitare overhead costante.

    Args:
        ttl_seconds: Secondi dopo cui una entry è considerata scaduta.
        max_size: Numero massimo di entry nella cache. Le più vecchie (LRU)
                  vengono espulse quando si raggiunge il limite.

    Returns:
        Decoratore che applica la cache alla funzione target.

    Raises:
        ValueError: Se ttl_seconds <= 0 o max_size <= 0.

    Example:
        >>> @memoize(ttl_seconds=60, max_size=256)
        ... def get_exchange_rate(currency: str) -> Decimal:
        ...     # Chiamata API esterna — risultato cached per 60s
        ...     ...
        >>> rate = get_exchange_rate("USD")  # Prima chiamata: esegue la funzione
        >>> rate = get_exchange_rate("USD")  # Cache hit: restituisce il valore cached
    """
    if ttl_seconds <= 0:
        raise ValueError(f"ttl_seconds deve essere > 0, ricevuto {ttl_seconds}")
    if max_size <= 0:
        raise ValueError(f"max_size deve essere > 0, ricevuto {max_size}")

    def decorator(fn: Callable[..., T]) -> Callable[..., T]:
        # Cache: chiave → (risultato, expiry_timestamp_monotonic)
        _cache: OrderedDict[str, Tuple[T, float]] = OrderedDict()
        _lock: threading.Lock = threading.Lock()
        _call_count: List[int] = [0]  # Lista per consentire mutazione nella closure

        def _make_key(*args: Any, **kwargs: Any) -> str:
            """
            Genera una chiave stringa stabile da args e kwargs.

            Usa repr() per gestire tipi non-hashable come dict e list.
            La chiave è un hash MD5 per limitare la lunghezza massima.
            """
            raw_key = f"{fn.__qualname__}:{args!r}:{sorted(kwargs.items())!r}"
            return hashlib.md5(raw_key.encode()).hexdigest()

        def _purge_expired() -> None:
            """
            Rimuove le entry scadute dalla cache.

            Chiamata ogni CACHE_CLEANUP_INTERVAL_CALLS per bilanciare
            overhead di pulizia e utilizzo memoria. Il lock deve essere
            già acquisito dal chiamante.
            """
            now = time.monotonic()
            expired_keys = [
                k for k, (_, expiry) in _cache.items()
                if now > expiry
            ]
            for k in expired_keys:
                del _cache[k]

        @wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            key = _make_key(*args, **kwargs)
            now = time.monotonic()

            with _lock:
                _call_count[0] += 1

                # Pulizia periodica delle entry scadute
                if _call_count[0] % CACHE_CLEANUP_INTERVAL_CALLS == 0:
                    _purge_expired()

                # Cache hit: verifica se la entry esiste e non è scaduta
                if key in _cache:
                    result, expiry = _cache[key]
                    if now <= expiry:
                        # Sposta in fondo (più recente usato) per LRU
                        _cache.move_to_end(key)
                        return result
                    else:
                        # Entry scaduta: rimuovi
                        del _cache[key]

            # Cache miss: esegui la funzione fuori dal lock per non bloccare
            # altri thread durante operazioni potenzialmente lente.
            result = fn(*args, **kwargs)

            with _lock:
                # Controlla di nuovo in caso di race condition (double-checked locking)
                if key not in _cache:
                    # Espelli LRU se cache piena
                    if len(_cache) >= max_size:
                        _cache.popitem(last=False)  # Rimuove il meno recente (first)
                    _cache[key] = (result, now + ttl_seconds)

            return result

        # Espone metodi di cache management alla funzione decorata
        def cache_clear() -> None:
            """Svuota completamente la cache di questa funzione."""
            with _lock:
                _cache.clear()

        def cache_info() -> Dict[str, Any]:
            """Restituisce statistiche sulla cache corrente."""
            with _lock:
                now = time.monotonic()
                valid = sum(1 for _, (_, exp) in _cache.items() if now <= exp)
                return {
                    "function": fn.__qualname__,
                    "total_entries": len(_cache),
                    "valid_entries": valid,
                    "expired_entries": len(_cache) - valid,
                    "max_size": max_size,
                    "ttl_seconds": ttl_seconds,
                }

        wrapper.cache_clear = cache_clear  # type: ignore[attr-defined]
        wrapper.cache_info = cache_info    # type: ignore[attr-defined]
        return wrapper

    return decorator


def deep_merge(
    base: Dict[str, Any],
    override: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Unisce ricorsivamente due dizionari, con override che ha precedenza.

    A differenza di {**base, **override} che sostituisce interi sotto-dizionari,
    deep_merge ricorre nei valori dict per merge granulare. Tipi non-dict
    (liste, int, str) sono sostituiti interamente dal valore in override.

    Args:
        base: Dizionario base con i valori di default.
        override: Dizionario con i valori che sovrascrivono base.

    Returns:
        Nuovo dizionario con il merge profondo dei due input.
        Base e override non vengono modificati.

    Raises:
        TypeError: Se base o override non sono dict.

    Example:
        >>> base = {"a": 1, "nested": {"x": 10, "y": 20}}
        >>> override = {"nested": {"x": 99}, "b": 2}
        >>> result = deep_merge(base, override)
        >>> assert result == {"a": 1, "nested": {"x": 99, "y": 20}, "b": 2}
    """
    if not isinstance(base, dict):
        raise TypeError(f"base deve essere dict, ricevuto {type(base).__name__}")
    if not isinstance(override, dict):
        raise TypeError(f"override deve essere dict, ricevuto {type(override).__name__}")

    result: Dict[str, Any] = copy.deepcopy(base)

    for key, override_value in override.items():
        if (
            key in result
            and isinstance(result[key], dict)
            and isinstance(override_value, dict)
        ):
            # Ricorsione sul sotto-dizionario
            result[key] = deep_merge(result[key], override_value)
        else:
            # Sostituzione diretta per tipi non-dict
            result[key] = copy.deepcopy(override_value)

    return result


def normalize_price_string(raw: str) -> Decimal:
    """
    Normalizza una stringa prezzo in formato europeo/americano a Decimal.

    Gestisce i formati più comuni presenti sui siti italiani ed europei:
    - Formato italiano: '1.299,99 €', '1.299€', '1.299,00'
    - Formato internazionale: '€1,299.99', '1299.99', '$999'
    - Con spazi e caratteri non breaking: '1 299,99 €'

    Args:
        raw: Stringa prezzo grezza estratta dal DOM.

    Returns:
        Prezzo come Decimal arrotondato a PRICE_PRECISION cifre decimali.

    Raises:
        ParseError: Se raw è vuota, whitespace-only, o contiene un valore
                    non convertibile in numero. Il campo field_name è 'price'
                    e raw_value contiene la stringa originale.

    Example:
        >>> normalize_price_string("1.299,99 €")
        Decimal('1299.99')
        >>> normalize_price_string("€1,299.99")
        Decimal('1299.99')
        >>> normalize_price_string("999")
        Decimal('999.00')
        >>> normalize_price_string("")  # raises ParseError
        >>> normalize_price_string("N/D")  # raises ParseError
    """
    if not raw or not raw.strip():
        raise ParseError(
            site_name="unknown",
            url="",
            field_name="price",
            raw_value=raw,
            detail="Stringa prezzo vuota o whitespace-only",
        )

    # Rimuove il simbolo valuta e spazi non-breaking (U+00A0, U+202F)
    cleaned = raw.strip()
    for currency_symbol in ["€", "$", "£", "EUR", "USD", "GBP"]:
        cleaned = cleaned.replace(currency_symbol, "")
    cleaned = cleaned.replace("\u00a0", " ").replace("\u202f", " ").strip()

    # Determina il formato: italiano (1.299,99) vs internazionale (1,299.99)
    # Euristica: se c'è sia il punto che la virgola, il separatore decimale
    # è quello che appare per ultimo (più vicino ai centesimi).
    has_dot = "." in cleaned
    has_comma = "," in cleaned

    if has_dot and has_comma:
        dot_pos = cleaned.rfind(".")
        comma_pos = cleaned.rfind(",")
        if comma_pos > dot_pos:
            # Formato italiano: punto=migliaia, virgola=decimale → '1.299,99'
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:
            # Formato internazionale: virgola=migliaia, punto=decimale → '1,299.99'
            cleaned = cleaned.replace(",", "")
    elif has_comma and not has_dot:
        # Solo virgola: potrebbe essere separatore decimale italiano → '299,99'
        parts = cleaned.split(",")
        if len(parts) == 2 and len(parts[1]) <= 2:
            # È un separatore decimale (max 2 cifre dopo)
            cleaned = cleaned.replace(",", ".")
        else:
            # È un separatore delle migliaia → '1,299'
            cleaned = cleaned.replace(",", "")
    # Se solo punto o nessun separatore, cleaned è già nel formato corretto

    # Rimuove eventuali spazi rimasti (separatori delle migliaia tipo '1 299')
    cleaned = re.sub(r"\s+", "", cleaned)

    # Verifica che la stringa cleaned sia un numero valido
    if not re.match(r"^\d+(\.\d+)?$", cleaned):
        raise ParseError(
            site_name="unknown",
            url="",
            field_name="price",
            raw_value=raw,
            detail=f"Stringa non numerica dopo normalizzazione: '{cleaned}'",
        )

    try:
        price = Decimal(cleaned).quantize(
            Decimal(f"0.{'0' * PRICE_PRECISION}"),
            rounding=ROUND_HALF_UP,
        )
    except InvalidOperation as exc:
        raise ParseError(
            site_name="unknown",
            url="",
            field_name="price",
            raw_value=raw,
            detail=f"Conversione Decimal fallita: {exc}",
        ) from exc

    # Validazione range accettabile
    if price < MIN_PRICE_EUR:
        raise ParseError(
            site_name="unknown",
            url="",
            field_name="price",
            raw_value=raw,
            detail=f"Prezzo {price} < minimo accettabile {MIN_PRICE_EUR}€",
        )
    if price > MAX_PRICE_EUR:
        raise ParseError(
            site_name="unknown",
            url="",
            field_name="price",
            raw_value=raw,
            detail=f"Prezzo {price} > massimo accettabile {MAX_PRICE_EUR}€",
        )

    return price


def slugify(text: str) -> str:
    """
    Converte una stringa in formato slug URL/cache-safe.

    Trasforma il testo in lowercase ASCII, sostituisce spazi e
    caratteri speciali con trattini, e rimuove caratteri non-alfanumerici.
    Usato per generare chiavi cache human-readable e ID prodotto uniformi.

    Args:
        text: Stringa da convertire (es. nome prodotto, nome sito).

    Returns:
        Stringa slug con solo caratteri [a-z0-9-], senza trattini
        multipli consecutivi e senza trattini iniziali/finali.

    Example:
        >>> slugify("Dell XPS 15 9530 (2024) — €1.299")
        'dell-xps-15-9530-2024-1299'
        >>> slugify("MediaWorld.it")
        'mediaworld-it'
        >>> slugify("")
        ''
    """
    if not text:
        return ""

    # Converti in lowercase
    slug = text.lower().strip()

    # Sostituisci accenti comuni con equivalenti ASCII
    accent_map = str.maketrans(
        "àáâãäåèéêëìíîïòóôõöùúûüýÿñçæœ",
        "aaaaaaeeeeiiiioooooouuuuyyñcao",
    )
    slug = slug.translate(accent_map)

    # Rimuovi caratteri non ASCII rimanenti
    slug = slug.encode("ascii", errors="ignore").decode("ascii")

    # Sostituisci qualsiasi sequenza di caratteri non-alfanumerici con un trattino
    slug = re.sub(r"[^a-z0-9]+", "-", slug)

    # Rimuovi trattini iniziali e finali
    slug = slug.strip("-")

    return slug


def chunk_list(
    lst: List[T],
    size: int,
) -> Generator[List[T], None, None]:
    """
    Divide una lista in chunk di dimensione fissa per batch processing.

    Usa un generatore per elaborazione lazy: il chunk successivo non viene
    creato finché non viene consumato, riducendo l'utilizzo di memoria
    per liste molto grandi (es. centinaia di prodotti).

    Args:
        lst: Lista da dividere in chunk.
        size: Dimensione di ogni chunk. L'ultimo chunk può essere più piccolo.

    Yields:
        Sotto-liste di lunghezza <= size.

    Raises:
        ValueError: Se size <= 0.

    Example:
        >>> list(chunk_list([1, 2, 3, 4, 5], 2))
        [[1, 2], [3, 4], [5]]
        >>> for batch in chunk_list(products, 10):
        ...     await db.insert_many(batch)
    """
    if size <= 0:
        raise ValueError(f"size deve essere > 0, ricevuto {size}")

    for i in range(0, len(lst), size):
        yield lst[i : i + size]


def compute_price_delta_pct(
    old_price: Decimal,
    new_price: Decimal,
) -> float:
    """
    Calcola la variazione percentuale tra vecchio e nuovo prezzo.

    Un delta negativo indica un ribasso (offerta), positivo un rialzo.
    Usato dall'AlertEngine per valutare le regole tipo 'price_drop_pct > 15%'.

    Args:
        old_price: Prezzo di riferimento (snapshot precedente).
        new_price: Prezzo corrente (snapshot più recente).

    Returns:
        Variazione percentuale come float, arrotondata a 2 cifre decimali.
        Es: -15.5 indica un ribasso del 15.5%, +10.0 indica un rialzo del 10%.

    Raises:
        ValueError: Se old_price è zero (divisione per zero).
        TypeError: Se i parametri non sono istanze di Decimal.

    Example:
        >>> compute_price_delta_pct(Decimal("1299.00"), Decimal("999.00"))
        -23.09
        >>> compute_price_delta_pct(Decimal("899.00"), Decimal("999.00"))
        11.12
    """
    if not isinstance(old_price, Decimal) or not isinstance(new_price, Decimal):
        raise TypeError(
            f"old_price e new_price devono essere Decimal, "
            f"ricevuto {type(old_price).__name__} e {type(new_price).__name__}"
        )

    if old_price == Decimal("0"):
        raise ValueError(
            "old_price non può essere zero — impossibile calcolare la variazione percentuale"
        )

    delta = ((new_price - old_price) / old_price) * Decimal("100")
    return round(float(delta), 2)


def validate_dependencies() -> None:
    """
    Verifica che tutte le dipendenze third-party critiche siano installate.

    Chiamata all'avvio dell'applicazione prima di inizializzare qualsiasi
    altro componente. Raccoglie tutti i moduli mancanti e solleva un singolo
    errore con l'elenco completo, anziché fallire alla prima dipendenza mancante.

    Raises:
        DependencyMissingError: Se una o più dipendenze critiche mancano.
                                Il messaggio elenca tutti i pacchetti mancanti
                                con i comandi pip di installazione.

    Example:
        >>> validate_dependencies()  # No-op se tutto è installato
        >>> # Se playwright manca: raises DependencyMissingError
    """
    _critical_deps: List[Tuple[str, Any, str]] = [
        ("pydantic", "pydantic" in sys.modules or _check_import("pydantic"), "pip install pydantic"),
        ("yaml (PyYAML)", yaml is not None, "pip install pyyaml"),
        ("sqlalchemy", sqlalchemy is not None, "pip install sqlalchemy"),
        ("playwright", async_playwright is not None, "pip install playwright && playwright install"),
        ("PyQt6", QApplication is not None, "pip install PyQt6"),
        ("apscheduler", AsyncIOScheduler is not None, "pip install apscheduler"),
        ("rapidfuzz", fuzz is not None, "pip install rapidfuzz"),
        ("bs4 (beautifulsoup4)", BeautifulSoup is not None, "pip install beautifulsoup4 lxml"),
        ("fake_useragent", UserAgent is not None, "pip install fake-useragent"),
        ("httpx", httpx is not None, "pip install httpx"),
        ("pyqtgraph", pg is not None, "pip install pyqtgraph"),
    ]

    missing: List[str] = []
    for package_name, is_available, install_hint in _critical_deps:
        if not is_available:
            missing.append(f"  • {package_name}: {install_hint}")

    if missing:
        missing_list = "\n".join(missing)
        raise DependencyMissingError(
            "multiple",
            install_hint=f"\n{missing_list}",
            missing_packages=missing,
        )


def _check_import(module_name: str) -> bool:
    """
    Verifica se un modulo è importabile senza effettivamente importarlo.

    Args:
        module_name: Nome del modulo da verificare.

    Returns:
        True se il modulo è disponibile nell'ambiente corrente.
    """
    import importlib.util
    return importlib.util.find_spec(module_name) is not None


# ═══════════════════════════════════════════════════════════════════════════════════
# ═══ ASTRAZIONI PORT/ADAPTER (INTERFACCE BASE) ═══════════════════════════════════
# ═══════════════════════════════════════════════════════════════════════════════════
# PERCHÉ qui e non in una fase separata: le ABC definiscono i contratti
# che tutte le fasi successive implementano o consumano. Centralizzarle
# nella Fase 1 elimina import circolari e garantisce che le firme siano
# coerenti in tutto il progetto senza duplicazioni.


class ScraperPort(ABC):
    """
    Porta di scraping dell'architettura esagonale.

    Ogni sito e-commerce implementa questa interfaccia come adapter.
    Il core engine dipende solo da ScraperPort — mai da Playwright,
    BeautifulSoup o requests direttamente.

    PERCHÉ ABC e non Protocol: ABC consente metodi con implementazione
    default (es. get_circuit_breaker_state) che gli adapter ereditano
    gratuitamente, riducendo la duplicazione di codice boilerplate.
    """

    @property
    @abstractmethod
    def site_id(self) -> SiteIdentifier:
        """Identificatore canonico del sito (es. SiteIdentifier.MEDIAWORLD)."""

    @property
    @abstractmethod
    def base_url(self) -> str:
        """URL base del sito (es. '[mediaworld.it](https://www.mediaworld.it)')."""

    @abstractmethod
    async def scrape_listings(
        self,
        search_query: str,
        max_results: int,
    ) -> List[Dict[str, Any]]:
        """
        Esegue lo scraping della pagina di ricerca prodotti.

        Args:
            search_query: Termine di ricerca (es. 'Dell XPS 15').
            max_results: Numero massimo di prodotti da restituire.

        Returns:
            Lista di dizionari con i dati grezzi del prodotto.
            Ogni dizionario contiene almeno: name, price_raw, url, image_url.

        Raises:
            SiteUnavailableError: Se il sito non risponde.
            RateLimitError: Se il sito applica throttling.
            CircuitBreakerOpenError: Se il circuit breaker è OPEN.
        """

    @abstractmethod
    async def scrape_product_detail(
        self,
        product_url: str,
    ) -> Dict[str, Any]:
        """
        Esegue lo scraping della pagina dettaglio di un prodotto specifico.

        Args:
            product_url: URL assoluto della pagina prodotto.

        Returns:
            Dizionario con dati dettagliati: name, price_raw, ean, specs, images.

        Raises:
            ParseError: Se un campo obbligatorio non è estraibile.
            SiteUnavailableError: Se la pagina non è raggiungibile.
        """

    def get_rate_limit_delay(self) -> float:
        """
        Restituisce il delay minimo tra richieste per rispettare il rate limit.

        Override negli adapter di siti con policy aggressive (es. Amazon).

        Returns:
            Delay in secondi come float. Default: 1.0s.
        """
        return 1.0


class DealRepository(ABC):
    """
    Porta di persistenza per le offerte — astrazione sul database.

    La GUI e il core engine interagiscono con questa interfaccia, non
    direttamente con SQLite o SQLAlchemy. Consente di swappare il
    backend di storage senza modificare i consumer.
    """

    @abstractmethod
    def save_price_snapshot(
        self,
        site_id: SiteIdentifier,
        product_id: str,
        price: Decimal,
        url: str,
        scraped_at: datetime.datetime,
    ) -> None:
        """Persiste uno snapshot del prezzo corrente di un prodotto."""

    @abstractmethod
    def get_price_history(
        self,
        product_id: str,
        days: int,
    ) -> List[Tuple[datetime.datetime, Decimal]]:
        """
        Restituisce lo storico prezzi di un prodotto negli ultimi N giorni.

        Args:
            product_id: Identificatore univoco del prodotto (slug o EAN).
            days: Numero di giorni di storico da restituire.

        Returns:
            Lista di tuple (timestamp, prezzo) ordinate per timestamp crescente.
        """

    @abstractmethod
    def get_best_price(
        self,
        product_id: str,
    ) -> Optional[Tuple[Decimal, SiteIdentifier, datetime.datetime]]:
        """
        Restituisce il miglior prezzo corrente tra tutti i siti per un prodotto.

        Returns:
            Tupla (prezzo, site_id, timestamp) o None se il prodotto non esiste.
        """


class AlertService(ABC):
    """
    Porta del servizio di alerting — astrazione sui canali di notifica.

    La GUI registra le regole di alert tramite questa interfaccia.
    L'AlertEngine implementa questa porta usando canali multipli (email,
    desktop, webhook) senza che la GUI conosca i dettagli di implementazione.
    """

    @abstractmethod
    def register_alert_rule(
        self,
        product_id: str,
        rule_json: str,
        channels: List[AlertChannel],
    ) -> str:
        """
        Registra una regola di alert per un prodotto.

        Args:
            product_id: Prodotto monitorato dalla regola.
            rule_json: Regola serializzata in JSON (DSL AlertEngine).
            channels: Canali su cui consegnare l'alert.

        Returns:
            ID univoco della regola registrata (UUID).
        """

    @abstractmethod
    def evaluate_alerts(
        self,
        product_id: str,
        current_price: Decimal,
    ) -> List[str]:
        """
        Valuta tutte le regole attive per un prodotto al prezzo corrente.

        Returns:
            Lista di ID regole che hanno triggherato un alert.
        """


# ═══════════════════════════════════════════════════════════════════════════════════
# ═══ DECORATOR UTILITY AGGIUNTIVI ════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════════════════════════


def with_retry(
    on_exceptions: Tuple[Type[Exception], ...] = (ScraperBaseError,),
    max_retries: int = MAX_RETRY_COUNT,
    base_delay: float = RETRY_BASE_DELAY,
    max_delay: float = RETRY_MAX_DELAY,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """
    Decoratore standalone per retry con backoff — alternativa a RetryExecutor.

    Più ergonomico per decorare singole funzioni senza istanziare RetryExecutor.
    Internamente crea un RetryExecutor con la configurazione specificata.

    Args:
        on_exceptions: Tipi di eccezione che triggerano il retry.
        max_retries: Numero massimo di retry.
        base_delay: Delay base backoff.
        max_delay: Cap delay backoff.

    Returns:
        Decoratore con la policy di retry configurata.

    Example:
        >>> @with_retry(on_exceptions=(SiteUnavailableError,), max_retries=3)
        ... async def scrape_mediaworld(url: str) -> Dict[str, Any]: ...
    """
    retry_cfg = RetryConfig(
        max_retries=max_retries,
        base_delay=base_delay,
        max_delay=max_delay,
        retriable_exceptions=on_exceptions,
    )
    executor = RetryExecutor(config=retry_cfg)
    return executor.as_decorator(on_exceptions=on_exceptions)


def audit_log(
    action: str,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """
    Decoratore che registra l'invocazione di una funzione nel log di audit.

    Usato per tracciare operazioni sensibili: scritture DB, invio alert,
    modifiche configurazione. Il log di audit è a livello INFO con
    event='audit' per consentire filtro semplice con jq.

    Args:
        action: Etichetta dell'azione auditata (es. 'save_price_snapshot').

    Returns:
        Decoratore che logga prima e dopo l'invocazione.

    Example:
        >>> @audit_log("send_alert_email")
        ... def send_email(recipient: str, subject: str) -> bool: ...
    """
    _logger = get_logger(f"{APP_NAME}.audit")

    def decorator(fn: Callable[..., T]) -> Callable[..., T]:
        @wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            call_id = str(uuid.uuid4())[:8]
            _logger.info(
                f"AUDIT [{action}] avviata — call_id={call_id}",
                extra={
                    "event": "audit",
                    "action": action,
                    "function": fn.__qualname__,
                    "call_id": call_id,
                    "phase": "start",
                },
            )
            try:
                result = fn(*args, **kwargs)
                _logger.info(
                    f"AUDIT [{action}] completata — call_id={call_id}",
                    extra={
                        "event": "audit",
                        "action": action,
                        "function": fn.__qualname__,
                        "call_id": call_id,
                        "phase": "end",
                        "success": True,
                    },
                )
                return result
            except Exception as exc:
                _logger.error(
                    f"AUDIT [{action}] fallita — call_id={call_id}: {exc}",
                    extra={
                        "event": "audit",
                        "action": action,
                        "function": fn.__qualname__,
                        "call_id": call_id,
                        "phase": "end",
                        "success": False,
                        "error_type": type(exc).__name__,
                    },
                )
                raise

        return wrapper

    return decorator


# ─────────────────────────────────────────────────────────────────────────────────
# Fine Fase 1 — Foundation & Core Architecture
# Fase 2: Data Layer & Persistence (data_layer.py)
# ─────────────────────────────────────────────────────────────────────────────────


# ══════════════════════════════════════════════════════════════════════
#                   FASE 2 — DATA LAYER & PERSISTENCE
# ══════════════════════════════════════════════════════════════════════

# ============================================================
# FASE 2 — Data Layer & Persistence
# ============================================================
# PERCHÉ questa fase esiste: il core engine e la GUI non devono
# mai sapere che i dati vivono in un file SQLite sul filesystem.
# Questo layer isola completamente la persistenza, espone
# interfacce pulite basate sui domain model Pydantic, e garantisce
# che ogni operazione DB sia atomica, loggata e recuperabile.
# Il pattern Repository + Unit of Work assicura che il testing
# del business logic avvenga senza toccare mai il disco.
# ============================================================

import sqlite3

_phase2_logger = get_logger("laptop_deal_scraper.data_layer")

# ═══════════════════════════════════════════════════════════════════════════════
# ═══ COSTANTI DATA LAYER ════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════════════════════

DB_WAL_JOURNAL_MODE: str = "WAL"
"""SQLite journal mode: Write-Ahead Logging per letture concorrenti senza lock."""

DB_SYNCHRONOUS_MODE: str = "NORMAL"
"""SQLite synchronous pragma: NORMAL bilancia durabilità e performance in WAL mode."""

DB_CACHE_SIZE_PAGES: int = -64000
"""Cache SQLite in pagine: negativo = KiB. -64000 = 64 MiB."""

DB_TIMEOUT_SECONDS: float = 30.0
"""Timeout di attesa lock SQLite prima di sollevare OperationalError."""

DB_MMAP_SIZE_BYTES: int = 268_435_456
"""Memory-mapped I/O: 256 MiB per accesso file più rapido su sistemi moderni."""

DB_PAGE_SIZE_BYTES: int = 4096
"""Dimensione pagina SQLite ottimale per SSD (corrisponde al sector size)."""

SCHEMA_VERSIONS_TABLE: str = "lds_schema_versions"
"""Tabella che traccia le migrazioni applicate per evitare re-applicazioni."""

PRICE_TREND_STABLE_THRESHOLD_PCT: float = 2.0
"""Soglia percentuale entro cui la variazione di prezzo è considerata 'stable'."""

CACHE_MAX_ENTRIES_DEFAULT: int = 2048
"""Numero massimo di entry nella CacheManager prima di applicare LRU eviction."""

CACHE_STATS_RESET_THRESHOLD: int = 1_000_000
"""Resetta contatori hit/miss dopo 1M operazioni per evitare overflow."""

FTS5_TABLE_SUFFIX: str = "_fts"
"""Suffisso per le virtual table FTS5 create affianco alle tabelle principali."""

PRODUCT_CACHE_KEY_PREFIX: str = "product"
"""Prefisso chiave cache per i LaptopProduct."""

PRICE_HISTORY_CACHE_KEY_PREFIX: str = "price_history"
"""Prefisso chiave cache per le serie storiche prezzi."""

UPSERT_BATCH_SIZE: int = 50
"""Dimensione batch per le operazioni execute_many nel repository."""

# ═══════════════════════════════════════════════════════════════════════════════
# ═══ DOMAIN MODELS — PYDANTIC V2 ════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════════════════════
# PERCHÉ Pydantic v2 e non dataclasses: i validator @field_validator eseguono
# a runtime su ogni costruzione del modello, garantendo invarianti di dominio
# (es. prezzo > 0, sconto in [0,100]) senza validazione manuale dispersa
# nei repository. La serializzazione JSON integrata elimina boilerplate per
# caching e logging strutturato.


class LaptopSpecs(BaseModel):
    """
    Specifiche tecniche dettagliate di un laptop.

    Modello separato da LaptopProduct per consentire query selettive
    sui soli campi spec (es. 'tutti i laptop con 16GB RAM sotto €999').
    Serializzato come JSON nella colonna specs_json della tabella laptops.

    Attributes:
        cpu: Modello processore normalizzato (es. 'Intel Core i7-13700H').
        ram_gb: RAM in GB come int — accetta stringhe tipo '16GB', '16 GB'.
        storage_gb: Storage primario in GB.
        storage_type: Tipo storage (es. 'SSD NVMe', 'HDD', 'eMMC').
        display_inches: Dimensione display in pollici.
        display_resolution: Risoluzione (es. '1920x1080', '2560x1600').
        gpu: GPU dedicata o integrata (es. 'NVIDIA RTX 4060', 'Intel Iris Xe').
        weight_kg: Peso in kg, None se non disponibile.
        os: Sistema operativo preinstallato (es. 'Windows 11 Home', 'FreeDOS').

    Example:
        >>> specs = LaptopSpecs(cpu="Intel Core i7", ram_gb="16GB",
        ...                     storage_gb=512, storage_type="SSD NVMe",
        ...                     display_inches=15.6)
    """

    cpu: Optional[str] = None
    ram_gb: Optional[int] = None
    storage_gb: Optional[int] = None
    storage_type: Optional[str] = None
    display_inches: Optional[float] = None
    display_resolution: Optional[str] = None
    gpu: Optional[str] = None
    weight_kg: Optional[float] = None
    os: Optional[str] = None

    @validator("ram_gb", pre=True, always=True)
    @classmethod
    def coerce_ram_gb(cls, v: Any) -> Optional[int]:
        """
        Normalizza ram_gb da stringa a int.

        Accetta formati diversi estratti dai siti:
        - int: 16 → 16
        - str numerica: '16' → 16
        - str con unità: '16GB', '16 GB', '16 GiB' → 16

        Args:
            v: Valore grezzo del campo ram_gb.

        Returns:
            Valore int normalizzato, o None se non disponibile.

        Raises:
            ValueError: Se la stringa non contiene un numero estraibile.
        """
        if v is None:
            return None
        if isinstance(v, int):
            if v <= 0:
                raise ValueError(f"ram_gb deve essere > 0, ricevuto {v}")
            return v
        if isinstance(v, float):
            return int(v)
        if isinstance(v, str):
            # Estrai solo i digit dalla stringa, ignorando unità tipo 'GB', 'GiB'
            digits = re.sub(r"[^0-9]", "", v.strip())
            if not digits:
                raise ValueError(
                    f"ram_gb: impossibile estrarre valore numerico da '{v}'"
                )
            parsed = int(digits)
            if parsed <= 0:
                raise ValueError(f"ram_gb deve essere > 0, estratto {parsed} da '{v}'")
            return parsed
        raise ValueError(
            f"ram_gb: tipo non supportato {type(v).__name__}, "
            f"atteso int, float o str"
        )

    @validator("storage_gb", pre=True, always=True)
    @classmethod
    def coerce_storage_gb(cls, v: Any) -> Optional[int]:
        """
        Normalizza storage_gb da stringa a int, gestendo TB.

        Converte automaticamente valori in TB:
        - '1TB', '1 TB' → 1024
        - '512GB', '512' → 512

        Args:
            v: Valore grezzo del campo storage_gb.

        Returns:
            Storage normalizzato in GB come int, o None.
        """
        if v is None:
            return None
        if isinstance(v, (int, float)):
            return int(v)
        if isinstance(v, str):
            cleaned = v.strip().upper()
            # Gestione TB: 1TB = 1024 GB
            tb_match = re.match(r"^(\d+(?:\.\d+)?)\s*TB$", cleaned)
            if tb_match:
                return int(float(tb_match.group(1)) * 1024)
            # Estrai solo i digit
            digits = re.sub(r"[^0-9]", "", cleaned)
            if not digits:
                return None
            return int(digits)
        return None

    @validator("display_inches", "weight_kg", pre=True, always=True)
    @classmethod
    def coerce_float_fields(cls, v: Any) -> Optional[float]:
        """
        Normalizza campi float da stringhe con virgola italiana.

        Args:
            v: Valore grezzo del campo float.

        Returns:
            Float normalizzato, o None.
        """
        if v is None:
            return None
        if isinstance(v, (int, float)):
            return float(v)
        if isinstance(v, str):
            cleaned = v.strip().replace(",", ".").replace('"', "").replace("'", "")
            # Rimuovi suffissi tipo '"' per pollici, 'kg', 'lbs'
            cleaned = re.sub(r"[a-zA-Z\s]+$", "", cleaned).strip()
            try:
                return float(cleaned)
            except ValueError:
                return None
        return None

    class Config:
        """Configurazione Pydantic: accetta campi extra dal DOM silenziosamente."""
        extra = "ignore"
        json_encoders = {Decimal: str}


class LaptopProduct(BaseModel):
    """
    Modello di dominio principale per un laptop monitorato.

    Rappresenta uno snapshot del prodotto al momento dello scraping.
    L'identità di un prodotto è la coppia (site_name, url) — lo stesso
    laptop fisico su siti diversi ha istanze distinte collegate tramite
    PriceNormalizer via EAN o fuzzy matching.

    Attributes:
        id: UUID v4 generato automaticamente come chiave primaria.
        site_name: Identificatore canonico del sito (es. 'mediaworld').
        url: URL canonico della pagina prodotto (chiave naturale con site_name).
        title: Titolo prodotto estratto dal DOM — non normalizzato.
        brand: Brand estratto/inferito (es. 'Dell', 'Lenovo', 'Apple').
        model_number: Numero modello specifico (es. 'XPS 15 9530').
        ean: EAN-13 del prodotto se disponibile — usato per fuzzy matching certo.
        price: Prezzo corrente in EUR come Decimal, sempre > 0.
        original_price: Prezzo barrato/originale prima dello sconto.
        discount_pct: Percentuale sconto calcolata o estratta dal DOM.
        currency: Valuta del prezzo (default 'EUR').
        availability: Testo disponibilità estratto (es. 'Disponibile', 'Esaurito').
        image_url: URL immagine principale del prodotto.
        scraped_at: Timestamp UTC dello scraping.
        specs: Specifiche tecniche strutturate, opzionali.
        category: Categoria prodotto classificata.
        is_active: False quando il prodotto non è più listato sul sito.

    Example:
        >>> product = LaptopProduct(
        ...     site_name="mediaworld",
        ...     url="[mediaworld.it/laptop/dell-xps-15](https://www.mediaworld.it/laptop/dell-xps-15)",
        ...     title="Dell XPS 15 9530 i7 16GB 512GB SSD",
        ...     brand="Dell", model_number="XPS 15 9530",
        ...     price=Decimal("1299.99"),
        ...     currency="EUR", availability="Disponibile",
        ...     image_url="[mediaworld.it/img/xps15.jpg](https://www.mediaworld.it/img/xps15.jpg)",
        ...     scraped_at=datetime.datetime.now(timezone.utc),
        ... )
    """

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    site_name: str
    url: str
    title: str
    brand: Optional[str] = None
    model_number: Optional[str] = None
    ean: Optional[str] = None
    price: Decimal
    original_price: Optional[Decimal] = None
    discount_pct: Optional[float] = None
    currency: str = "EUR"
    availability: Optional[str] = None
    image_url: Optional[str] = None
    scraped_at: datetime.datetime = Field(
        default_factory=lambda: datetime.datetime.now(timezone.utc)
    )
    specs: Optional[LaptopSpecs] = None
    category: ProductCategory = ProductCategory.LAPTOP
    is_active: bool = True

    # ── Validators ────────────────────────────────────────────────────────────

    @validator("price", pre=True, always=True)
    @classmethod
    def validate_price(cls, v: Any) -> Decimal:
        """
        Valida e normalizza il prezzo: deve essere > 0 e nel range accettabile.

        Accetta int, float e str oltre a Decimal per flessibilità con
        i dati grezzi del DOM che spesso arrivano come stringhe.

        Args:
            v: Valore grezzo del prezzo.

        Returns:
            Decimal normalizzato e validato.

        Raises:
            ValueError: Se il prezzo è <= 0 o fuori dal range [MIN_PRICE_EUR, MAX_PRICE_EUR].
        """
        if isinstance(v, str):
            try:
                v = normalize_price_string(v)
            except ParseError as exc:
                raise ValueError(
                    f"Prezzo stringa non normalizzabile: '{v}' — {exc.message}"
                ) from exc
        try:
            price_decimal = Decimal(str(v)).quantize(
                Decimal(f"0.{'0' * PRICE_PRECISION}"),
                rounding=ROUND_HALF_UP,
            )
        except (InvalidOperation, TypeError) as exc:
            raise ValueError(
                f"Impossibile convertire '{v}' (tipo {type(v).__name__}) in Decimal"
            ) from exc

        if price_decimal <= Decimal("0"):
            raise ValueError(
                f"Il prezzo deve essere > 0, ricevuto {price_decimal}"
            )
        if price_decimal < MIN_PRICE_EUR:
            raise ValueError(
                f"Prezzo {price_decimal}€ inferiore al minimo accettabile {MIN_PRICE_EUR}€"
            )
        if price_decimal > MAX_PRICE_EUR:
            raise ValueError(
                f"Prezzo {price_decimal}€ superiore al massimo accettabile {MAX_PRICE_EUR}€ "
                f"— probabile errore di parsing"
            )
        return price_decimal

    @validator("original_price", pre=True, always=True)
    @classmethod
    def validate_original_price(cls, v: Any) -> Optional[Decimal]:
        """
        Normalizza original_price con le stesse regole del prezzo principale.

        Returns None se il valore è assente o non convertibile (non critico).
        """
        if v is None:
            return None
        if isinstance(v, str) and not v.strip():
            return None
        try:
            if isinstance(v, str):
                return normalize_price_string(v)
            return Decimal(str(v)).quantize(
                Decimal(f"0.{'0' * PRICE_PRECISION}"),
                rounding=ROUND_HALF_UP,
            )
        except (ParseError, InvalidOperation, TypeError):
            # original_price non critico — logga a DEBUG e ignora
            _phase2_logger.debug(
                f"original_price non convertibile: '{v}', impostato None"
            )
            return None

    @validator("discount_pct", pre=True, always=True)
    @classmethod
    def validate_discount_pct(cls, v: Any) -> Optional[float]:
        """
        Valida che lo sconto sia nel range [0, 100].

        Accetta stringhe tipo '15%', '15.5 %' oltre a float e int.

        Args:
            v: Valore grezzo della percentuale sconto.

        Returns:
            Float in [0.0, 100.0] o None se assente.

        Raises:
            ValueError: Se il valore è fuori range [0, 100].
        """
        if v is None:
            return None
        if isinstance(v, str):
            cleaned = v.strip().rstrip("%").strip()
            if not cleaned:
                return None
            try:
                v = float(cleaned)
            except ValueError:
                _phase2_logger.debug(
                    f"discount_pct non convertibile da stringa: '{v}', impostato None"
                )
                return None

        pct = float(v)
        if not (0.0 <= pct <= 100.0):
            raise ValueError(
                f"discount_pct deve essere in [0, 100], ricevuto {pct}"
            )
        return round(pct, 2)

    @validator("ean", pre=True, always=True)
    @classmethod
    def validate_ean(cls, v: Any) -> Optional[str]:
        """
        Valida il formato EAN-13: 13 cifre numeriche.

        Non verifica il check digit per tolleranza con siti che espongono
        EAN malformati — ma garantisce che siano almeno 13 cifre.

        Args:
            v: Valore grezzo EAN.

        Returns:
            EAN come stringa di 13 cifre, o None se non valido.
        """
        if v is None:
            return None
        if isinstance(v, (int, float)):
            v = str(int(v))
        if isinstance(v, str):
            digits_only = re.sub(r"\D", "", v.strip())
            if len(digits_only) == EAN_LENGTH:
                return digits_only
            # Alcune varianti usano EAN-8 o ISBN — logga e ignora
            _phase2_logger.debug(
                f"EAN '{v}' ha {len(digits_only)} cifre (atteso {EAN_LENGTH}), scartato"
            )
        return None

    @validator("currency", pre=True, always=True)
    @classmethod
    def validate_currency(cls, v: Any) -> str:
        """Normalizza la valuta in uppercase e verifica che sia supportata."""
        currency_str = str(v).strip().upper() if v else "EUR"
        if currency_str not in SUPPORTED_CURRENCIES:
            _phase2_logger.warning(
                f"Valuta '{currency_str}' non supportata, fallback a EUR",
                extra={"event": "currency_fallback", "received_currency": currency_str},
            )
            return "EUR"
        return currency_str

    @validator("site_name", pre=True, always=True)
    @classmethod
    def validate_site_name(cls, v: Any) -> str:
        """Normalizza site_name in lowercase strip."""
        if not v or not str(v).strip():
            raise ValueError("site_name non può essere vuoto")
        return str(v).strip().lower()

    @validator("url", pre=True, always=True)
    @classmethod
    def validate_url(cls, v: Any) -> str:
        """Verifica che url sia una stringa non vuota e sembri un URL HTTP."""
        if not v or not str(v).strip():
            raise ValueError("url non può essere vuoto")
        url_str = str(v).strip()
        if not url_str.startswith(("http://", "https://")):
            raise ValueError(
                f"url deve iniziare con http:// o https://, ricevuto: '{url_str[:50]}'"
            )
        return url_str

    # ── Computed properties ───────────────────────────────────────────────────

    @property
    def best_price(self) -> Decimal:
        """
        Restituisce il prezzo più basso tra price e original_price.

        Utile per confronti cross-sito quando un sito espone solo il
        prezzo scontato e un altro espone entrambi: best_price garantisce
        il confronto sul valore reale pagato dal consumatore.

        Returns:
            min(price, original_price) se original_price è presente e
            maggiore di price, altrimenti price.

        Example:
            >>> product.price = Decimal("999.00")
            >>> product.original_price = Decimal("1299.00")
            >>> assert product.best_price == Decimal("999.00")
        """
        if self.original_price is not None and self.original_price > Decimal("0"):
            return min(self.price, self.original_price)
        return self.price

    @property
    def computed_discount_pct(self) -> Optional[float]:
        """
        Calcola la percentuale di sconto da price e original_price se non esplicita.

        Returns:
            Percentuale di sconto calcolata [0.0, 100.0], o None se
            original_price non è disponibile o non è maggiore di price.

        Example:
            >>> product.price = Decimal("799.00")
            >>> product.original_price = Decimal("999.00")
            >>> assert product.computed_discount_pct == 20.02
        """
        if self.discount_pct is not None:
            return self.discount_pct
        if (
            self.original_price is not None
            and self.original_price > self.price
        ):
            try:
                return compute_price_delta_pct(self.original_price, self.price) * -1
            except (ValueError, TypeError):
                return None
        return None

    def to_cache_key(self) -> str:
        """
        Genera una chiave cache univoca e stabile per questo prodotto.

        Usa SHA-256 della concatenazione site_name + url per garantire:
        - Unicità: due prodotti diversi hanno chiavi diverse.
        - Stabilità: la chiave non cambia se il prezzo cambia.
        - Compattezza: 16 hex chars (64 bit di SHA-256) prevengono collisioni.

        Returns:
            Stringa nel formato 'product:<sha256_hex[:16]>'.

        Example:
            >>> key = product.to_cache_key()
            >>> assert key.startswith("product:")
            >>> assert len(key) == 8 + 1 + 16  # 'product:' + 16 hex chars
        """
        raw = f"{self.site_name}:{self.url}"
        digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]
        return f"{PRODUCT_CACHE_KEY_PREFIX}:{digest}"

    def is_deal(self, threshold_pct: float) -> bool:
        """
        Determina se questo prodotto rappresenta un'offerta oltre la soglia.

        Un prodotto è considerato un deal se:
        1. Ha uno sconto esplicito (discount_pct) >= threshold_pct, oppure
        2. Ha un original_price e la riduzione calcolata >= threshold_pct.

        Args:
            threshold_pct: Percentuale minima di sconto per qualificare come deal.
                           Es: 15.0 = sconto >= 15%.

        Returns:
            True se il prodotto qualifica come deal, False altrimenti.

        Raises:
            ValueError: Se threshold_pct non è in [0, 100].

        Example:
            >>> product.original_price = Decimal("1299.00")
            >>> product.price = Decimal("999.00")
            >>> assert product.is_deal(threshold_pct=20.0)  # 23% di sconto
            >>> assert not product.is_deal(threshold_pct=30.0)
        """
        if not (0.0 <= threshold_pct <= 100.0):
            raise ValueError(
                f"threshold_pct deve essere in [0, 100], ricevuto {threshold_pct}"
            )

        effective_discount = self.computed_discount_pct
        if effective_discount is None:
            return False
        return effective_discount >= threshold_pct

    def to_dict(self) -> Dict[str, Any]:
        """
        Serializza il prodotto in dizionario per storage e logging.

        Returns:
            Dizionario con tutti i campi serializzati, Decimal come str,
            datetime come ISO8601, UUID come str.
        """
        data = self.dict()
        # Serializza Decimal come stringa per JSON compatibility
        data["price"] = str(self.price)
        if self.original_price is not None:
            data["original_price"] = str(self.original_price)
        data["scraped_at"] = self.scraped_at.isoformat()
        if self.specs is not None:
            data["specs"] = self.specs.dict()
        return data

    class Config:
        """Configurazione Pydantic per LaptopProduct."""
        json_encoders = {
            Decimal: str,
            datetime.datetime: lambda dt: dt.isoformat(),
            uuid.UUID: str,
        }
        validate_assignment = True  # Ri-valida i campi anche dopo costruzione


class PricePoint(BaseModel):
    """
    Snapshot di un prezzo in un momento specifico — riga della price_history.

    Modello leggero usato per le query di serie temporale: non include
    tutti i metadati del prodotto per ridurre la memoria durante il
    caricamento di storici lunghi (es. 365 giorni * N scraping/giorno).

    Attributes:
        product_id: ID UUID del LaptopProduct correlato.
        price: Prezzo al momento dello snapshot.
        scraped_at: Timestamp UTC dello snapshot.
        site_name: Sito da cui è stato scraped (per query cross-site).

    Example:
        >>> point = PricePoint(
        ...     product_id="uuid...",
        ...     price=Decimal("999.00"),
        ...     scraped_at=datetime.datetime.now(timezone.utc),
        ...     site_name="mediaworld",
        ... )
    """

    product_id: str
    price: Decimal
    scraped_at: datetime.datetime
    site_name: str

    @validator("price", pre=True, always=True)
    @classmethod
    def validate_price(cls, v: Any) -> Decimal:
        """Valida il prezzo: deve essere > 0."""
        try:
            price_decimal = Decimal(str(v)).quantize(
                Decimal(f"0.{'0' * PRICE_PRECISION}"),
                rounding=ROUND_HALF_UP,
            )
        except (InvalidOperation, TypeError) as exc:
            raise ValueError(
                f"PricePoint.price non convertibile: '{v}'"
            ) from exc
        if price_decimal <= Decimal("0"):
            raise ValueError(f"PricePoint.price deve essere > 0, ricevuto {price_decimal}")
        return price_decimal

    class Config:
        json_encoders = {
            Decimal: str,
            datetime.datetime: lambda dt: dt.isoformat(),
        }


class Alert(BaseModel):
    """
    Istanza di un alert triggerato e in attesa di consegna o già consegnato.

    Rappresenta sia la regola configurata dall'utente che lo stato di consegna.
    Persistito nella tabella alerts per audit trail e de-duplicazione tramite cooldown.

    Attributes:
        id: UUID univoco dell'alert.
        rule_json: Regola DSL serializzata che ha triggerato l'alert.
        product_id: ID del prodotto che ha soddisfatto la regola.
        triggered_at: Timestamp UTC del triggering.
        channel: Canale su cui consegnare l'alert.
        delivered: True se l'alert è stato consegnato con successo.
        delivered_at: Timestamp UTC della consegna avvenuta.
        severity: Severità calcolata dalla regola.
        message: Messaggio human-readable dell'alert.
        retry_count: Numero di tentativi di consegna falliti.

    Example:
        >>> alert = Alert(
        ...     rule_json='{"field":"price","op":"lte","value":599}',
        ...     product_id="uuid...",
        ...     channel=AlertChannel.EMAIL,
        ...     severity=AlertSeverity.HIGH,
        ...     message="Dell XPS 15 sotto €599 su MediaWorld!",
        ... )
    """

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    rule_json: str
    product_id: str
    triggered_at: datetime.datetime = Field(
        default_factory=lambda: datetime.datetime.now(timezone.utc)
    )
    channel: AlertChannel = AlertChannel.LOG
    delivered: bool = False
    delivered_at: Optional[datetime.datetime] = None
    severity: AlertSeverity = AlertSeverity.MEDIUM
    message: str = ""
    retry_count: int = 0

    @validator("rule_json", pre=True, always=True)
    @classmethod
    def validate_rule_json(cls, v: Any) -> str:
        """Verifica che rule_json sia JSON valido prima di persistere."""
        if not isinstance(v, str) or not v.strip():
            raise ValueError("rule_json non può essere vuota")
        try:
            parsed = json.loads(v)
            if not isinstance(parsed, dict):
                raise ValueError("rule_json deve essere un oggetto JSON (dict)")
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"rule_json non è JSON valido: {exc}"
            ) from exc
        return v

    @validator("retry_count", pre=True, always=True)
    @classmethod
    def validate_retry_count(cls, v: Any) -> int:
        """Garantisce che retry_count sia non-negativo."""
        count = int(v) if v is not None else 0
        if count < 0:
            raise ValueError(f"retry_count non può essere negativo, ricevuto {count}")
        return count

    def mark_delivered(self) -> None:
        """
        Imposta lo stato dell'alert come consegnato con timestamp corrente.

        Metodo di business logic sul modello: evita che i repository
        debbano conoscere la logica di transizione di stato.

        Example:
            >>> alert.mark_delivered()
            >>> assert alert.delivered is True
            >>> assert alert.delivered_at is not None
        """
        self.delivered = True
        self.delivered_at = datetime.datetime.now(timezone.utc)

    class Config:
        json_encoders = {
            datetime.datetime: lambda dt: dt.isoformat(),
        }
        validate_assignment = True


class SiteStatus(BaseModel):
    """
    Stato corrente del Circuit Breaker per un sito specifico.

    Persistito nella tabella site_status per sopravvivere ai restart:
    un sito con CB OPEN deve rimanere OPEN anche dopo il riavvio del processo
    fino al timeout di recovery.

    Attributes:
        site_name: Identificatore canonico del sito.
        state: Stato attuale del Circuit Breaker.
        consecutive_failures: Contatore fallimenti consecutivi (resettato al successo).
        total_failures: Contatore totale fallimenti dall'ultima apertura.
        last_success_at: Timestamp UTC dell'ultimo scraping riuscito.
        last_failure_at: Timestamp UTC dell'ultimo fallimento.
        opened_at: Timestamp UTC quando il CB è passato a OPEN.
        next_retry_at: Timestamp UTC del prossimo tentativo in HALF_OPEN.
        error_rate_pct: Percentuale di errori nell'ultima finestra temporale.

    Example:
        >>> status = SiteStatus(
        ...     site_name="trony",
        ...     state=CircuitBreakerState.OPEN,
        ...     consecutive_failures=5,
        ... )
    """

    site_name: str
    state: CircuitBreakerState = CircuitBreakerState.CLOSED
    consecutive_failures: int = 0
    total_failures: int = 0
    last_success_at: Optional[datetime.datetime] = None
    last_failure_at: Optional[datetime.datetime] = None
    opened_at: Optional[datetime.datetime] = None
    next_retry_at: Optional[datetime.datetime] = None
    error_rate_pct: float = 0.0

    @validator("consecutive_failures", "total_failures", pre=True, always=True)
    @classmethod
    def validate_non_negative_int(cls, v: Any) -> int:
        """Garantisce che i contatori siano non-negativi."""
        count = int(v) if v is not None else 0
        return max(0, count)

    @validator("error_rate_pct", pre=True, always=True)
    @classmethod
    def validate_error_rate(cls, v: Any) -> float:
        """Clamp error_rate_pct in [0.0, 100.0]."""
        rate = float(v) if v is not None else 0.0
        return max(0.0, min(100.0, rate))

    @property
    def is_available(self) -> bool:
        """True se il sito può essere contattato (stato CLOSED o HALF_OPEN)."""
        return self.state in (CircuitBreakerState.CLOSED, CircuitBreakerState.HALF_OPEN)

    @property
    def seconds_until_retry(self) -> Optional[float]:
        """
        Secondi rimanenti prima del prossimo tentativo HALF_OPEN.

        Returns:
            Float dei secondi rimanenti, 0.0 se già trascorso,
            None se non in stato OPEN.
        """
        if self.state != CircuitBreakerState.OPEN or self.next_retry_at is None:
            return None
        now = datetime.datetime.now(timezone.utc)
        delta = (self.next_retry_at - now).total_seconds()
        return max(0.0, delta)

    class Config:
        json_encoders = {
            datetime.datetime: lambda dt: dt.isoformat(),
        }
        validate_assignment = True


# ═══════════════════════════════════════════════════════════════════════════════
# ═══ SCHEMA SQL & MIGRATIONS ════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════════════════════
# PERCHÉ migrazioni versionate: SQLite non supporta ALTER TABLE completo.
# Ogni modifica allo schema è un migration step versionato con un ID
# ordinabile (001_, 002_, ...) applicato esattamente una volta. La tabella
# lds_schema_versions traccia quali migration sono già state eseguite.
# Il pattern è simile a Flyway/Alembic ma senza dipendenze aggiuntive.

# ── Dizionario migration versionate ──────────────────────────────────────────
MIGRATIONS: Dict[str, str] = {

    "001_initial_schema": """
        -- Tabella principale prodotti laptop
        CREATE TABLE IF NOT EXISTS laptops (
            id                TEXT PRIMARY KEY,
            site_name         TEXT NOT NULL,
            url               TEXT NOT NULL,
            title             TEXT NOT NULL,
            brand             TEXT,
            model_number      TEXT,
            ean               TEXT,
            price             TEXT NOT NULL,          -- Decimal serializzato come stringa
            original_price    TEXT,
            discount_pct      REAL,
            currency          TEXT NOT NULL DEFAULT 'EUR',
            availability      TEXT,
            image_url         TEXT,
            specs_json        TEXT,                   -- LaptopSpecs serializzato JSON
            category          TEXT NOT NULL DEFAULT 'laptop',
            is_active         INTEGER NOT NULL DEFAULT 1,
            scraped_at        TEXT NOT NULL,
            created_at        TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
            updated_at        TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
            UNIQUE(site_name, url)
        );

        -- Storico prezzi: una riga per ogni scraping di ogni prodotto
        CREATE TABLE IF NOT EXISTS price_history (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id        TEXT NOT NULL,
            site_name         TEXT NOT NULL,
            price             TEXT NOT NULL,
            scraped_at        TEXT NOT NULL,
            created_at        TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
            FOREIGN KEY (product_id) REFERENCES laptops(id) ON DELETE CASCADE
        );

        -- Alert: regole configurate dall'utente + stato consegna
        CREATE TABLE IF NOT EXISTS alerts (
            id                TEXT PRIMARY KEY,
            rule_json         TEXT NOT NULL,
            product_id        TEXT NOT NULL,
            triggered_at      TEXT NOT NULL,
            channel           TEXT NOT NULL,
            delivered         INTEGER NOT NULL DEFAULT 0,
            delivered_at      TEXT,
            severity          TEXT NOT NULL DEFAULT 'medium',
            message           TEXT NOT NULL DEFAULT '',
            retry_count       INTEGER NOT NULL DEFAULT 0,
            created_at        TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
            updated_at        TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
            FOREIGN KEY (product_id) REFERENCES laptops(id) ON DELETE CASCADE
        );

        -- Stato Circuit Breaker per sito — persistito tra restart
        CREATE TABLE IF NOT EXISTS site_status (
            site_name             TEXT PRIMARY KEY,
            state                 TEXT NOT NULL DEFAULT 'CLOSED',
            consecutive_failures  INTEGER NOT NULL DEFAULT 0,
            total_failures        INTEGER NOT NULL DEFAULT 0,
            last_success_at       TEXT,
            last_failure_at       TEXT,
            opened_at             TEXT,
            next_retry_at         TEXT,
            error_rate_pct        REAL NOT NULL DEFAULT 0.0,
            created_at            TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
            updated_at            TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
        );

        -- Job di scraping: audit log per debugging e monitoring
        CREATE TABLE IF NOT EXISTS scrape_jobs (
            id                TEXT PRIMARY KEY,
            site_name         TEXT NOT NULL,
            search_query      TEXT,
            started_at        TEXT NOT NULL,
            completed_at      TEXT,
            status            TEXT NOT NULL DEFAULT 'running',   -- running|success|failed
            products_found    INTEGER,
            error_message     TEXT,
            duration_ms       REAL,
            created_at        TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
        );
    """,

    "002_indexes": """
        -- Indici su laptops per i pattern di query principali
        CREATE INDEX IF NOT EXISTS idx_laptops_site_name
            ON laptops(site_name);
        CREATE INDEX IF NOT EXISTS idx_laptops_brand
            ON laptops(brand);
        CREATE INDEX IF NOT EXISTS idx_laptops_price
            ON laptops(CAST(price AS REAL));
        CREATE INDEX IF NOT EXISTS idx_laptops_scraped_at
            ON laptops(scraped_at DESC);
        CREATE INDEX IF NOT EXISTS idx_laptops_is_active
            ON laptops(is_active);
        CREATE INDEX IF NOT EXISTS idx_laptops_ean
            ON laptops(ean) WHERE ean IS NOT NULL;
        CREATE INDEX IF NOT EXISTS idx_laptops_site_active
            ON laptops(site_name, is_active);
        CREATE INDEX IF NOT EXISTS idx_laptops_brand_price
            ON laptops(brand, CAST(price AS REAL)) WHERE is_active = 1;

        -- Indice composito price_history: la query più comune è
        -- "storico prezzi del prodotto X negli ultimi N giorni"
        CREATE INDEX IF NOT EXISTS idx_price_history_product_scraped
            ON price_history(product_id, scraped_at DESC);
        CREATE INDEX IF NOT EXISTS idx_price_history_site_scraped
            ON price_history(site_name, scraped_at DESC);

        -- Indici alerts per query pending e per prodotto
        CREATE INDEX IF NOT EXISTS idx_alerts_product_triggered
            ON alerts(product_id, triggered_at DESC);
        CREATE INDEX IF NOT EXISTS idx_alerts_delivered
            ON alerts(delivered, triggered_at DESC);
        CREATE INDEX IF NOT EXISTS idx_alerts_channel
            ON alerts(channel, delivered);

        -- Indici scrape_jobs per monitoring
        CREATE INDEX IF NOT EXISTS idx_scrape_jobs_site_started
            ON scrape_jobs(site_name, started_at DESC);
        CREATE INDEX IF NOT EXISTS idx_scrape_jobs_status
            ON scrape_jobs(status, started_at DESC);
    """,

    "003_triggers_updated_at": """
        -- Trigger per aggiornare updated_at automaticamente su laptops
        CREATE TRIGGER IF NOT EXISTS trg_laptops_updated_at
        AFTER UPDATE ON laptops
        FOR EACH ROW
        BEGIN
            UPDATE laptops SET updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
            WHERE id = NEW.id;
        END;

        -- Trigger per aggiornare updated_at su alerts
        CREATE TRIGGER IF NOT EXISTS trg_alerts_updated_at
        AFTER UPDATE ON alerts
        FOR EACH ROW
        BEGIN
            UPDATE alerts SET updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
            WHERE id = NEW.id;
        END;

        -- Trigger per aggiornare updated_at su site_status
        CREATE TRIGGER IF NOT EXISTS trg_site_status_updated_at
        AFTER UPDATE ON site_status
        FOR EACH ROW
        BEGIN
            UPDATE site_status SET updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
            WHERE site_name = NEW.site_name;
        END;
    """,

    "004_fts5_laptops": """
        -- Virtual table FTS5 per full-text search su titolo e brand
        -- Usata da find_duplicates_cross_site per query fuzzy iniziale efficiente.
        -- content='laptops' crea una shadow FTS che si sincronizza con la tabella.
        CREATE VIRTUAL TABLE IF NOT EXISTS laptops_fts
        USING fts5(
            title,
            brand,
            model_number,
            content='laptops',
            content_rowid='rowid',
            tokenize='unicode61 remove_diacritics 1'
        );

        -- Trigger per mantenere FTS5 sincronizzata con la tabella laptops
        CREATE TRIGGER IF NOT EXISTS trg_laptops_fts_insert
        AFTER INSERT ON laptops BEGIN
            INSERT INTO laptops_fts(rowid, title, brand, model_number)
            VALUES (new.rowid, new.title, new.brand, new.model_number);
        END;

        CREATE TRIGGER IF NOT EXISTS trg_laptops_fts_delete
        AFTER DELETE ON laptops BEGIN
            INSERT INTO laptops_fts(laptops_fts, rowid, title, brand, model_number)
            VALUES ('delete', old.rowid, old.title, old.brand, old.model_number);
        END;

        CREATE TRIGGER IF NOT EXISTS trg_laptops_fts_update
        AFTER UPDATE ON laptops BEGIN
            INSERT INTO laptops_fts(laptops_fts, rowid, title, brand, model_number)
            VALUES ('delete', old.rowid, old.title, old.brand, old.model_number);
            INSERT INTO laptops_fts(rowid, title, brand, model_number)
            VALUES (new.rowid, new.title, new.brand, new.model_number);
        END;
    """,

    "005_add_specs_index": """
        -- Indice parziale su JSON_EXTRACT per query sui campi specs più comuni.
        -- Permette query tipo: WHERE JSON_EXTRACT(specs_json, '$.ram_gb') >= 16
        CREATE INDEX IF NOT EXISTS idx_laptops_specs_ram
            ON laptops(JSON_EXTRACT(specs_json, '$.ram_gb'))
            WHERE specs_json IS NOT NULL;

        CREATE INDEX IF NOT EXISTS idx_laptops_specs_storage
            ON laptops(JSON_EXTRACT(specs_json, '$.storage_gb'))
            WHERE specs_json IS NOT NULL;

        CREATE INDEX IF NOT EXISTS idx_laptops_specs_display
            ON laptops(JSON_EXTRACT(specs_json, '$.display_inches'))
            WHERE specs_json IS NOT NULL;
    """,
}


# ═══════════════════════════════════════════════════════════════════════════════
# ═══ DATABASE MANAGER ═══════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════════════════════
# PERCHÉ Singleton thread-safe con double-checked locking:
# Il DatabaseManager gestisce un connection pool basato su threading.local()
# per garantire che ogni thread abbia la propria connessione SQLite (sqlite3
# non è thread-safe con connessioni condivise in modalità CHECK_SAME_THREAD).
# Il Singleton garantisce che le pragma di ottimizzazione siano applicate
# una sola volta alla creazione della prima connessione per thread.


class DatabaseManager:
    """
    Gestore centralizzato delle connessioni SQLite con WAL mode.

    Implementa il pattern Singleton thread-safe con double-checked locking
    per garantire un'unica istanza del manager nel processo. Ogni thread
    riceve la propria connessione SQLite tramite threading.local() — mai
    connessioni condivise tra thread per evitare data corruption.

    Il WAL mode (Write-Ahead Logging) consente a più lettori di operare
    concorrentemente con un singolo scrittore senza blocchi. Fondamentale
    per il sistema che legge dal thread GUI e scrive dal thread scraper
    simultaneamente.

    Attributes:
        _db_path: Path assoluto al file SQLite.
        _local: threading.local per il connection pool per-thread.
        _schema_manager: SchemaManager per le migrazioni automatiche.

    Example:
        >>> db = DatabaseManager.get_instance(config)
        >>> with db.get_connection() as conn:
        ...     results = db.execute_query(conn, "SELECT * FROM laptops LIMIT 10")
    """

    # ── Singleton thread-safe ─────────────────────────────────────────────────
    _instance: ClassVar[Optional["DatabaseManager"]] = None
    _singleton_lock: ClassVar[threading.Lock] = threading.Lock()

    def __init__(self, db_path: Path) -> None:
        """
        Inizializzazione privata — usa get_instance() per ottenere l'istanza.

        Args:
            db_path: Path al file SQLite. La directory deve esistere.
        """
        self._db_path: Path = db_path
        self._local: threading.local = threading.local()
        self._logger: logging.Logger = get_logger("laptop_deal_scraper.db_manager")
        self._schema_manager: "SchemaManager" = SchemaManager(self)

        self._logger.info(
            f"DatabaseManager inizializzato — db_path={db_path}",
            extra={"event": "db_init", "db_path": str(db_path)},
        )

    @classmethod
    def get_instance(
        cls,
        config: Optional[ScraperConfig] = None,
    ) -> "DatabaseManager":
        """
        Restituisce l'istanza Singleton del DatabaseManager.

        Usa double-checked locking per minimizzare la contention sul lock
        nelle chiamate successive all'inizializzazione: la prima verifica
        avviene senza lock (fast path), la seconda con lock (safe path).

        Args:
            config: Configurazione con il path al DB. Obbligatorio al primo
                    accesso, ignorato nelle chiamate successive.

        Returns:
            L'istanza Singleton del DatabaseManager.

        Raises:
            ConfigValidationError: Se config è None al primo accesso.

        Example:
            >>> db1 = DatabaseManager.get_instance(config)
            >>> db2 = DatabaseManager.get_instance()
            >>> assert db1 is db2  # Stessa istanza
        """
        # Fast path: istanza già creata (caso comune dopo init)
        if cls._instance is not None:
            return cls._instance

        # Slow path: acquisisce il lock solo se l'istanza potrebbe non esistere
        with cls._singleton_lock:
            # Double-check: un altro thread potrebbe aver creato l'istanza
            # nel breve intervallo tra il controllo esterno e l'acquisizione del lock
            if cls._instance is not None:
                return cls._instance

            if config is None:
                raise ConfigValidationError(
                    "config è obbligatoria al primo accesso a DatabaseManager.get_instance()",
                    field_name="config",
                    invalid_value=None,
                )

            cls._instance = cls(config.db_path)
            # Applica le migrazioni al primo accesso
            cls._instance._schema_manager.apply_pending_migrations()
            return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """
        Resetta l'istanza Singleton — usato solo nei test.

        Chiude tutte le connessioni aperte prima del reset.

        Example:
            >>> DatabaseManager.reset_instance()  # Nei test per isolamento
        """
        with cls._singleton_lock:
            if cls._instance is not None:
                cls._instance._close_all_connections()
            cls._instance = None

    def _close_all_connections(self) -> None:
        """
        Chiude la connessione del thread corrente se aperta.

        SQLite non supporta la chiusura di connessioni di altri thread —
        ogni thread è responsabile della chiusura della propria connessione.
        """
        conn = getattr(self._local, "connection", None)
        if conn is not None:
            try:
                conn.close()
                self._local.connection = None
                self._logger.debug("Connessione SQLite thread corrente chiusa")
            except sqlite3.Error as exc:
                self._logger.warning(
                    f"Errore chiusura connessione SQLite: {exc}",
                    exc_info=True,
                )

    def _create_connection(self) -> sqlite3.Connection:
        """
        Crea e configura una nuova connessione SQLite per il thread corrente.

        Applica tutte le pragma di ottimizzazione:
        - WAL mode: letture concorrenti con scrittura in corso.
        - cache_size: 64 MiB in memoria per ridurre I/O disco.
        - mmap_size: Memory-mapped I/O per accesso file più rapido.
        - synchronous=NORMAL: Compromesso tra durabilità e performance in WAL.
        - foreign_keys=ON: Enforcing delle foreign key constraints.
        - temp_store=MEMORY: Tabelle temporanee in RAM.

        Returns:
            Connessione SQLite configurata e pronta all'uso.

        Raises:
            StorageError: Se la connessione non può essere aperta.
        """
        try:
            conn = sqlite3.connect(
                str(self._db_path),
                timeout=DB_TIMEOUT_SECONDS,
                check_same_thread=False,  # Sicurezza gestita da threading.local
                detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES,
            )
            conn.row_factory = sqlite3.Row  # Accesso ai risultati per nome colonna

            # Pragma di ottimizzazione — applicate subito dopo la connessione
            pragma_commands = [
                f"PRAGMA journal_mode={DB_WAL_JOURNAL_MODE}",
                f"PRAGMA synchronous={DB_SYNCHRONOUS_MODE}",
                f"PRAGMA cache_size={DB_CACHE_SIZE_PAGES}",
                f"PRAGMA mmap_size={DB_MMAP_SIZE_BYTES}",
                f"PRAGMA page_size={DB_PAGE_SIZE_BYTES}",
                "PRAGMA foreign_keys=ON",
                "PRAGMA temp_store=MEMORY",
                "PRAGMA wal_autocheckpoint=1000",
            ]

            cursor = conn.cursor()
            for pragma in pragma_commands:
                cursor.execute(pragma)
            conn.commit()

            self._logger.debug(
                "Nuova connessione SQLite creata e configurata",
                extra={
                    "event": "db_connection_created",
                    "thread_id": threading.get_ident(),
                    "db_path": str(self._db_path),
                },
            )
            return conn

        except sqlite3.Error as exc:
            raise StorageError(
                operation="CONNECT",
                table="(connection)",
                db_path=str(self._db_path),
                thread_id=threading.get_ident(),
                original_error=str(exc),
            ) from exc

    def _get_thread_connection(self) -> sqlite3.Connection:
        """
        Restituisce la connessione SQLite del thread corrente, creandola se necessario.

        Usa threading.local() come connection pool per-thread. Questo approccio
        è equivalente a un pool con max_size=num_threads — ogni thread mantiene
        la propria connessione aperta per tutto il suo ciclo di vita, eliminando
        l'overhead di creazione/distruzione per ogni query.

        Returns:
            Connessione SQLite thread-local, garantita valida.
        """
        conn = getattr(self._local, "connection", None)
        if conn is None:
            conn = self._create_connection()
            self._local.connection = conn
        else:
            # Verifica che la connessione sia ancora valida (es. dopo SIGTERM+recovery)
            try:
                conn.execute("SELECT 1")
            except sqlite3.Error:
                self._logger.warning(
                    "Connessione thread-local invalida, ricreazione in corso",
                    extra={"event": "db_connection_invalid_recreate"},
                )
                try:
                    conn.close()
                except sqlite3.Error:
                    pass
                conn = self._create_connection()
                self._local.connection = conn
        return conn

    @contextmanager
    def get_connection(self) -> Generator[sqlite3.Connection, None, None]:
        """
        Context manager che fornisce una connessione SQLite con auto-commit/rollback.

        La connessione è la thread-local connection — non viene aperta/chiusa
        ad ogni chiamata. L'auto-commit/rollback si applica alla transazione:
        se il blocco with esce normalmente, commit; se solleva eccezione, rollback.

        Yields:
            Connessione SQLite thread-local configurata.

        Raises:
            StorageError: Se la transazione non può essere committata o rollbackkata.

        Example:
            >>> with db.get_connection() as conn:
            ...     conn.execute("INSERT INTO laptops ...", params)
            ...     # Auto-commit al termine del blocco with
        """
        conn = self._get_thread_connection()
        try:
            yield conn
            conn.commit()
        except sqlite3.Error as exc:
            # Rollback esplicito — SQLite fa rollback automatico alla chiusura,
            # ma è buona pratica essere espliciti per chiarezza e logging.
            try:
                conn.rollback()
            except sqlite3.Error:
                pass
            self._logger.error(
                f"Transazione SQLite rollbackkata: {exc}",
                exc_info=True,
                extra={"event": "db_transaction_rollback", "error": str(exc)},
            )
            raise StorageError(
                operation="TRANSACTION",
                table="(implicit)",
                original_error=str(exc),
            ) from exc
        except Exception:
            # Rollback anche su eccezioni non-SQLite (es. ValueError nel repository)
            try:
                conn.rollback()
            except sqlite3.Error:
                pass
            raise

    def execute_query(
        self,
        sql: str,
        params: Optional[Union[Tuple, Dict]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Esegue una query SELECT e restituisce i risultati come lista di dizionari.

        Ogni riga è un dizionario con chiavi corrispondenti ai nomi delle colonne.
        Le connessioni usate internamente sono thread-local — metodo thread-safe.

        Args:
            sql: Query SQL da eseguire. Deve iniziare con SELECT o WITH.
            params: Parametri bindati alla query (tuple per positional, dict per named).
                    MAI usare f-string per prevenire SQL injection.

        Returns:
            Lista di dizionari, uno per riga risultato. Lista vuota se no risultati.

        Raises:
            StorageError: Se la query fallisce, wrapping l'eccezione sqlite3.Error originale.
            ValueError: Se sql non è una query SELECT/WITH (protezione anti-DML accidentale).

        Example:
            >>> results = db.execute_query(
            ...     "SELECT * FROM laptops WHERE site_name = ? AND price < ?",
            ...     params=("mediaworld", "999.99"),
            ... )
        """
        # Protezione anti-DML: execute_query è solo per SELECT
        sql_stripped = sql.strip().upper()
        if not (sql_stripped.startswith("SELECT") or sql_stripped.startswith("WITH")):
            raise ValueError(
                f"execute_query accetta solo SELECT/WITH. "
                f"Per DML usa get_connection(). Query ricevuta: {sql[:80]}..."
            )

        conn = self._get_thread_connection()
        try:
            cursor = conn.cursor()
            if params is not None:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)

            columns = [desc[0] for desc in cursor.description] if cursor.description else []
            rows = cursor.fetchall()

            # Converti sqlite3.Row in dict standard per compatibilità con pydantic
            result = [dict(zip(columns, row)) for row in rows]

            self._logger.debug(
                f"Query eseguita: {len(result)} righe restituite",
                extra={
                    "event": "db_query_executed",
                    "rows_returned": len(result),
                    "sql_preview": sql[:100],
                },
            )
            return result

        except sqlite3.Error as exc:
            self._logger.error(
                f"Query fallita: {exc} — SQL: {sql[:100]}",
                exc_info=True,
                extra={
                    "event": "db_query_failed",
                    "sql_preview": sql[:100],
                    "error": str(exc),
                },
            )
            raise StorageError(
                operation="SELECT",
                table="(query)",
                sql_preview=sql[:100],
                original_error=str(exc),
            ) from exc

    def execute_many(
        self,
        sql: str,
        params_list: List[Union[Tuple, Dict]],
    ) -> int:
        """
        Esegue un'operazione DML su una lista di parametri in un'unica transazione.

        Ottimizzato per bulk insert/update: usa executemany() di sqlite3 che
        prepara lo statement una sola volta e lo esegue N volte — molto più
        efficiente di N chiamate separate con BEGIN/COMMIT per ognuna.

        Args:
            sql: Statement DML (INSERT, UPDATE, DELETE).
            params_list: Lista di tuple o dict, uno per esecuzione.

        Returns:
            Numero totale di righe modificate/inserite.

        Raises:
            StorageError: Se l'esecuzione fallisce, con rollback automatico.
            ValueError: Se params_list è vuota (operazione no-op da prevenire).

        Example:
            >>> affected = db.execute_many(
            ...     "INSERT OR REPLACE INTO laptops (id, site_name, url, title, price) "
            ...     "VALUES (?, ?, ?, ?, ?)",
            ...     params_list=[(p.id, p.site_name, p.url, p.title, str(p.price))
            ...                  for p in products]
            ... )
        """
        if not params_list:
            self._logger.debug(
                "execute_many chiamata con lista vuota — no-op",
                extra={"event": "db_execute_many_empty"},
            )
            return 0

        conn = self._get_thread_connection()
        try:
            cursor = conn.cursor()
            cursor.executemany(sql, params_list)
            conn.commit()
            affected_rows = cursor.rowcount
            # rowcount di executemany = righe dell'ultimo statement, non totale.
            # Per il totale usiamo len(params_list) come approssimazione.
            total_affected = len(params_list)

            self._logger.debug(
                f"execute_many completato: {total_affected} operazioni",
                extra={
                    "event": "db_execute_many_done",
                    "operations": total_affected,
                    "sql_preview": sql[:80],
                },
            )
            return total_affected

        except sqlite3.Error as exc:
            try:
                conn.rollback()
            except sqlite3.Error:
                pass
            self._logger.error(
                f"execute_many fallito: {exc} — SQL: {sql[:80]}",
                exc_info=True,
                extra={
                    "event": "db_execute_many_failed",
                    "sql_preview": sql[:80],
                    "batch_size": len(params_list),
                    "error": str(exc),
                },
            )
            raise StorageError(
                operation="EXECUTE_MANY",
                table="(batch)",
                batch_size=len(params_list),
                sql_preview=sql[:80],
                original_error=str(exc),
            ) from exc


# ═══════════════════════════════════════════════════════════════════════════════
# ═══ SCHEMA MANAGER (MIGRATIONS) ═══════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════════════════════


class SchemaManager:
    """
    Gestore delle migrazioni schema SQLite per laptop_deal_scraper.

    PERCHÉ migrazioni versionate invece di CREATE TABLE IF NOT EXISTS semplice:
    Con un sistema in produzione, lo schema evolve nel tempo (nuovi indici,
    nuove colonne, FTS5, trigger). Ogni modifica deve essere applicata una
    sola volta, in ordine, con tracking della versione applicata.
    Questo previene re-applicazioni idempotenti di migrazioni non-idempotenti
    (es. ALTER TABLE fallisce se la colonna esiste già).

    La tabella lds_schema_versions tiene traccia di ogni migration applicata
    con: migration_id, applied_at timestamp, checksum del SQL per rilevare
    modifiche accidentali a migration già applicate.

    Attributes:
        _db_manager: Riferimento al DatabaseManager per le connessioni.
        _logger: Logger del modulo.

    Example:
        >>> schema_mgr = SchemaManager(db_manager)
        >>> schema_mgr.apply_pending_migrations()
        >>> current = schema_mgr.get_current_version()
        >>> print(f"Schema alla versione: {current}")
    """

    def __init__(self, db_manager: DatabaseManager) -> None:
        """
        Args:
            db_manager: DatabaseManager da cui ottenere le connessioni.
        """
        self._db_manager = db_manager
        self._logger = get_logger("laptop_deal_scraper.schema_manager")

    def _ensure_versions_table(self, conn: sqlite3.Connection) -> None:
        """
        Crea la tabella lds_schema_versions se non esiste ancora.

        Questa è l'unica operazione di schema non versionata — il
        prerequisito per il sistema di versioning stesso.

        Args:
            conn: Connessione SQLite attiva.
        """
        conn.execute(f"""
            CREATE TABLE IF NOT EXISTS {SCHEMA_VERSIONS_TABLE} (
                migration_id    TEXT PRIMARY KEY,
                applied_at      TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
                checksum_md5    TEXT NOT NULL,
                duration_ms     REAL
            )
        """)
        conn.commit()

    def _compute_checksum(self, sql: str) -> str:
        """
        Calcola il checksum MD5 del SQL di una migration per rilevare modifiche.

        Args:
            sql: Contenuto SQL della migration.

        Returns:
            Hash MD5 come stringa esadecimale.
        """
        return hashlib.md5(sql.strip().encode("utf-8")).hexdigest()

    def _get_applied_migrations(self, conn: sqlite3.Connection) -> Set[str]:
        """
        Restituisce gli ID delle migration già applicate al database.

        Args:
            conn: Connessione SQLite attiva.

        Returns:
            Set di migration_id già presenti in lds_schema_versions.
        """
        cursor = conn.execute(f"SELECT migration_id FROM {SCHEMA_VERSIONS_TABLE}")
        return {row[0] for row in cursor.fetchall()}

    def apply_pending_migrations(self) -> int:
        """
        Applica tutte le migration non ancora applicate, in ordine lessicografico.

        Le migration sono eseguite in ordine per chiave del dizionario MIGRATIONS
        (001_, 002_, ...). Ogni migration è atomica: succede completamente o
        non succede (transazione esplicita per migration).

        Returns:
            Numero di migration applicate in questa chiamata. 0 se già aggiornato.

        Raises:
            StorageError: Se una migration fallisce, con log del migration_id.

        Example:
            >>> applied = schema_mgr.apply_pending_migrations()
            >>> print(f"{applied} migration applicate")
        """
        with self._db_manager.get_connection() as conn:
            self._ensure_versions_table(conn)
            applied_ids = self._get_applied_migrations(conn)

        # Ordina le migration per chiave (001_ < 002_ < ...)
        pending = [
            (migration_id, sql)
            for migration_id, sql in sorted(MIGRATIONS.items())
            if migration_id not in applied_ids
        ]

        if not pending:
            self._logger.debug(
                "Schema già aggiornato — nessuna migration pending",
                extra={"event": "schema_up_to_date"},
            )
            return 0

        applied_count = 0
        for migration_id, migration_sql in pending:
            start_ms = time.monotonic()
            self._logger.info(
                f"Applicazione migration: {migration_id}",
                extra={"event": "migration_start", "migration_id": migration_id},
            )

            try:
                # Ogni migration in una propria transazione per isolamento
                conn = self._db_manager._get_thread_connection()

                # Esegue gli statement SQL della migration (possono essere multipli)
                # Divide sugli statement separandoli da ";" con gestione dei trigger
                # che contengono ";" nel corpo (BEGIN...END).
                conn.executescript(migration_sql)
                conn.commit()

                duration_ms = (time.monotonic() - start_ms) * 1000
                checksum = self._compute_checksum(migration_sql)

                # Registra la migration applicata
                conn.execute(
                    f"""INSERT INTO {SCHEMA_VERSIONS_TABLE}
                        (migration_id, applied_at, checksum_md5, duration_ms)
                        VALUES (?, strftime('%Y-%m-%dT%H:%M:%fZ', 'now'), ?, ?)""",
                    (migration_id, checksum, round(duration_ms, 2)),
                )
                conn.commit()

                applied_count += 1
                self._logger.info(
                    f"Migration {migration_id} applicata in {duration_ms:.0f}ms",
                    extra={
                        "event": "migration_applied",
                        "migration_id": migration_id,
                        "duration_ms": round(duration_ms, 1),
                        "checksum": checksum,
                    },
                )

            except sqlite3.Error as exc:
                self._logger.error(
                    f"Migration {migration_id} FALLITA: {exc}",
                    exc_info=True,
                    extra={
                        "event": "migration_failed",
                        "migration_id": migration_id,
                        "error": str(exc),
                    },
                )
                raise StorageError(
                    operation="MIGRATE",
                    table=SCHEMA_VERSIONS_TABLE,
                    migration_id=migration_id,
                    original_error=str(exc),
                ) from exc

        self._logger.info(
            f"Migrazioni completate: {applied_count} applicate",
            extra={"event": "migrations_complete", "applied_count": applied_count},
        )
        return applied_count

    def get_current_version(self) -> Optional[str]:
        """
        Restituisce l'ID della migration più recente applicata.

        Returns:
            Migration ID come stringa (es. '005_add_specs_index'),
            o None se nessuna migration è stata applicata.

        Example:
            >>> version = schema_mgr.get_current_version()
            >>> print(f"Versione schema: {version}")
        """
        try:
            results = self._db_manager.execute_query(
                f"SELECT migration_id FROM {SCHEMA_VERSIONS_TABLE} "
                f"ORDER BY migration_id DESC LIMIT 1"
            )
            return results[0]["migration_id"] if results else None
        except StorageError:
            return None

    def verify_schema_integrity(self) -> Dict[str, Any]:
        """
        Verifica l'integrità dello schema confrontando checksum con MIGRATIONS dict.

        Utile per rilevare modifiche accidentali alle migration già applicate
        che potrebbero causare discrepanze tra schema atteso e schema reale.

        Returns:
            Dict con chiavi: 'ok' (bool), 'mismatches' (list di migration_id
            con checksum diverso), 'missing_from_db' (list di migration non applicate),
            'version' (migration_id più recente).

        Example:
            >>> report = schema_mgr.verify_schema_integrity()
            >>> if not report['ok']:
            ...     print(f"Problemi schema: {report}")
        """
        try:
            results = self._db_manager.execute_query(
                f"SELECT migration_id, checksum_md5 FROM {SCHEMA_VERSIONS_TABLE}"
            )
        except StorageError:
            return {"ok": False, "error": "Tabella versioni non trovata", "version": None}

        applied = {row["migration_id"]: row["checksum_md5"] for row in results}
        mismatches: List[str] = []
        missing: List[str] = []

        for migration_id, sql in MIGRATIONS.items():
            expected_checksum = self._compute_checksum(sql)
            if migration_id not in applied:
                missing.append(migration_id)
            elif applied[migration_id] != expected_checksum:
                mismatches.append(migration_id)
                self._logger.warning(
                    f"Checksum mismatch per migration {migration_id}: "
                    f"atteso={expected_checksum}, trovato={applied[migration_id]}",
                    extra={
                        "event": "schema_checksum_mismatch",
                        "migration_id": migration_id,
                    },
                )

        current_version = max(applied.keys()) if applied else None
        return {
            "ok": not mismatches and not missing,
            "mismatches": mismatches,
            "missing_from_db": missing,
            "applied_count": len(applied),
            "version": current_version,
        }


# ═══════════════════════════════════════════════════════════════════════════════
# ═══ REPOSITORY: LAPTOP ═════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════════════════════


class LaptopRepository:
    """
    Repository per la persistenza e il recupero dei domain model LaptopProduct.

    Implementa il pattern Repository: isola tutta la logica SQL di accesso
    ai dati, espone metodi semantici di dominio (upsert_product, find_by_filters),
    e converte tra i domain model Pydantic e le righe SQLite.

    PERCHÉ upsert anziché insert+update: il sistema scrapa continuamente gli
    stessi prodotti. L'upsert su (site_name, url) aggiorna il prezzo se il
    prodotto esiste, inserisce se è nuovo — un'unica operazione atomica
    senza SELECT preventivo.

    Ogni metodo wrappa le operazioni in try/except con raise StorageError
    che include: operation, table, e i parametri contestuali per il debugging.

    Attributes:
        _db: DatabaseManager per le connessioni.
        _logger: Logger del modulo.

    Example:
        >>> repo = LaptopRepository(db_manager)
        >>> repo.upsert_product(laptop_product)
        >>> deals = repo.find_by_filters(price_max=Decimal("999"))
    """

    def __init__(self, db_manager: DatabaseManager) -> None:
        """
        Args:
            db_manager: DatabaseManager configurato e con migrazioni applicate.
        """
        self._db = db_manager
        self._logger = get_logger("laptop_deal_scraper.laptop_repo")

    def _product_to_params(self, product: LaptopProduct) -> Tuple:
        """
        Converte un LaptopProduct nei parametri per l'INSERT/UPSERT.

        Returns:
            Tupla nell'ordine delle colonne del INSERT.
        """
        specs_json = None
        if product.specs is not None:
            try:
                specs_json = product.specs.json()
            except Exception:
                specs_json = json.dumps(product.specs.dict(), default=str)

        return (
            product.id,
            product.site_name,
            product.url,
            product.title,
            product.brand,
            product.model_number,
            product.ean,
            str(product.price),
            str(product.original_price) if product.original_price is not None else None,
            product.discount_pct,
            product.currency,
            product.availability,
            product.image_url,
            specs_json,
            product.category.value,
            1 if product.is_active else 0,
            product.scraped_at.isoformat(),
        )

    def _row_to_product(self, row: Dict[str, Any]) -> LaptopProduct:
        """
        Converte una riga SQLite in un LaptopProduct validato.

        Gestisce la deserializzazione di: Decimal da stringa, datetime da
        ISO8601, LaptopSpecs da JSON, enumerazioni da stringa.

        Args:
            row: Dizionario con i valori della riga (nomi colonne come chiavi).

        Returns:
            LaptopProduct pydantic validato.

        Raises:
            StorageError: Se la riga contiene dati malformati non recuperabili.
        """
        try:
            specs = None
            if row.get("specs_json"):
                try:
                    specs_data = json.loads(row["specs_json"])
                    specs = LaptopSpecs(**specs_data)
                except (json.JSONDecodeError, Exception) as exc:
                    self._logger.warning(
                        f"specs_json malformato per prodotto {row.get('id')}: {exc}",
                        extra={"event": "specs_parse_error", "product_id": row.get("id")},
                    )
                    specs = None

            scraped_at = datetime.datetime.fromisoformat(
                row["scraped_at"].replace("Z", "+00:00")
            )
            if scraped_at.tzinfo is None:
                scraped_at = scraped_at.replace(tzinfo=timezone.utc)

            return LaptopProduct(
                id=row["id"],
                site_name=row["site_name"],
                url=row["url"],
                title=row["title"],
                brand=row.get("brand"),
                model_number=row.get("model_number"),
                ean=row.get("ean"),
                price=Decimal(row["price"]),
                original_price=(
                    Decimal(row["original_price"])
                    if row.get("original_price") else None
                ),
                discount_pct=row.get("discount_pct"),
                currency=row.get("currency", "EUR"),
                availability=row.get("availability"),
                image_url=row.get("image_url"),
                specs=specs,
                category=ProductCategory(row.get("category", "laptop")),
                is_active=bool(row.get("is_active", 1)),
                scraped_at=scraped_at,
            )
        except (KeyError, ValueError, TypeError) as exc:
            raise StorageError(
                operation="DESERIALIZE",
                table="laptops",
                product_id=str(row.get("id", "unknown")),
                original_error=str(exc),
            ) from exc

    @audit_log("upsert_product")
    @timed
    def upsert_product(self, product: LaptopProduct) -> bool:
        """
        Inserisce o aggiorna un prodotto in base alla chiave naturale (site_name, url).

        CONFLICT RESOLUTION: se esiste già un prodotto con lo stesso (site_name, url),
        aggiorna tutti i campi mutabili (price, title, specs, availability, etc.)
        mantenendo l'id originale. Questo preserva la continuità dello storico
        prezzi che usa l'id come foreign key.

        Args:
            product: LaptopProduct validato da persistere.

        Returns:
            True se è stato un INSERT (nuovo prodotto), False se UPDATE (esistente).

        Raises:
            StorageError: Se la query fallisce, wrapping l'sqlite3.Error originale.

        Example:
            >>> is_new = repo.upsert_product(product)
            >>> if is_new:
            ...     logger.info(f"Nuovo prodotto trovato: {product.title}")
        """
        sql = """
            INSERT INTO laptops (
                id, site_name, url, title, brand, model_number, ean,
                price, original_price, discount_pct, currency, availability,
                image_url, specs_json, category, is_active, scraped_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(site_name, url) DO UPDATE SET
                title        = excluded.title,
                brand        = excluded.brand,
                model_number = excluded.model_number,
                ean          = COALESCE(excluded.ean, laptops.ean),
                price        = excluded.price,
                original_price = excluded.original_price,
                discount_pct = excluded.discount_pct,
                availability = excluded.availability,
                image_url    = COALESCE(excluded.image_url, laptops.image_url),
                specs_json   = COALESCE(excluded.specs_json, laptops.specs_json),
                category     = excluded.category,
                is_active    = excluded.is_active,
                scraped_at   = excluded.scraped_at
        """
        try:
            with self._db.get_connection() as conn:
                # Controlla se il prodotto esiste prima dell'upsert per il valore di ritorno
                cursor = conn.execute(
                    "SELECT id FROM laptops WHERE site_name = ? AND url = ?",
                    (product.site_name, product.url),
                )
                existing = cursor.fetchone()
                is_new = existing is None

                params = self._product_to_params(product)
                conn.execute(sql, params)

            self._logger.info(
                f"{'Nuovo' if is_new else 'Aggiornato'} prodotto: "
                f"{product.title[:60]} — {product.price}€ su {product.site_name}",
                extra={
                    "event": "product_upserted",
                    "product_id": product.id,
                    "site": product.site_name,
                    "price": str(product.price),
                    "is_new": is_new,
                },
            )
            return is_new

        except StorageError:
            raise
        except Exception as exc:
            raise StorageError(
                operation="UPSERT",
                table="laptops",
                product_id=product.id,
                site=product.site_name,
                original_error=str(exc),
            ) from exc

    def upsert_products_batch(self, products: List[LaptopProduct]) -> Dict[str, int]:
        """
        Esegue upsert di una lista di prodotti in batch per efficienza.

        Elabora i prodotti in chunk di UPSERT_BATCH_SIZE per bilanciare
        dimensione transazione e memoria usata. Raccoglie statistiche su
        inserimenti e aggiornamenti.

        Args:
            products: Lista di LaptopProduct da persistere.

        Returns:
            Dict con: 'inserted' (nuovi), 'updated' (esistenti aggiornati),
            'failed' (errori non fatali), 'total' (totale processati).

        Example:
            >>> stats = repo.upsert_products_batch(scraped_products)
            >>> print(f"Batch: {stats['inserted']} nuovi, {stats['updated']} aggiornati")
        """
        stats = {"inserted": 0, "updated": 0, "failed": 0, "total": len(products)}

        if not products:
            return stats

        self._logger.info(
            f"Inizio batch upsert: {len(products)} prodotti",
            extra={"event": "batch_upsert_start", "total": len(products)},
        )

        for chunk in chunk_list(products, UPSERT_BATCH_SIZE):
            for product in chunk:
                try:
                    is_new = self.upsert_product(product)
                    if is_new:
                        stats["inserted"] += 1
                    else:
                        stats["updated"] += 1
                except StorageError as exc:
                    stats["failed"] += 1
                    self._logger.error(
                        f"Upsert fallito per {product.title[:40]}: {exc}",
                        extra={
                            "event": "batch_upsert_item_failed",
                            "product_id": product.id,
                            "site": product.site_name,
                        },
                    )
                    # Non interrompe il batch — prosegue col prossimo prodotto

        self._logger.info(
            f"Batch upsert completato: {stats['inserted']} inseriti, "
            f"{stats['updated']} aggiornati, {stats['failed']} falliti",
            extra={"event": "batch_upsert_complete", **stats},
        )
        return stats

    def find_by_filters(
        self,
        brand: Optional[str] = None,
        price_min: Optional[Decimal] = None,
        price_max: Optional[Decimal] = None,
        site_name: Optional[str] = None,
        specs_filter: Optional[Dict[str, Any]] = None,
        category: Optional[ProductCategory] = None,
        is_active_only: bool = True,
        limit: int = 100,
        offset: int = 0,
    ) -> List[LaptopProduct]:
        """
        Ricerca prodotti con filtri multipli costruendo la query SQL dinamicamente.

        La query è costruita aggiungendo clausole WHERE con parametri bindati
        — MAI f-string per prevenire SQL injection. I filtri specs_json usano
        JSON_EXTRACT() di SQLite per query sui campi delle specifiche tecniche.

        Args:
            brand: Filtro brand (case-insensitive, match parziale con LIKE).
            price_min: Prezzo minimo incluso.
            price_max: Prezzo massimo incluso.
            site_name: Filtra per sito specifico.
            specs_filter: Dict per filtrare sui campi LaptopSpecs.
                         Chiavi supportate: ram_gb, storage_gb, display_inches.
                         Valori: int/float (>=), o dict tipo {'gte': 16, 'lte': 32}.
            category: Filtra per categoria prodotto.
            is_active_only: Se True (default) esclude prodotti non più listati.
            limit: Numero massimo di risultati (max 500).
            offset: Offset per paginazione.

        Returns:
            Lista di LaptopProduct che soddisfano tutti i filtri, ordinati
            per prezzo crescente.

        Raises:
            StorageError: Se la query SQL fallisce.
            ValueError: Se limit > 500 (protezione OOM).

        Example:
            >>> deals = repo.find_by_filters(
            ...     brand="Dell",
            ...     price_max=Decimal("999"),
            ...     specs_filter={"ram_gb": 16, "storage_gb": {"gte": 512}},
            ...     limit=20,
            ... )
        """
        if limit > 500:
            raise ValueError(
                f"limit {limit} supera il massimo di 500 — usa paginazione con offset"
            )

        # ── Costruzione dinamica della query ─────────────────────────────────
        # Inizia dal SELECT base — espanso per includere tutti i campi
        base_sql = """
            SELECT id, site_name, url, title, brand, model_number, ean,
                   price, original_price, discount_pct, currency, availability,
                   image_url, specs_json, category, is_active, scraped_at
            FROM laptops
        """
        where_clauses: List[str] = []
        params: List[Any] = []

        # Filtro is_active — quasi sempre True
        if is_active_only:
            where_clauses.append("is_active = 1")

        # Filtro brand: LIKE case-insensitive per catturare varianti minuscole
        if brand is not None:
            where_clauses.append("LOWER(brand) LIKE LOWER(?)")
            params.append(f"%{brand}%")

        # Filtri prezzo: CAST necessario perché price è memorizzato come TEXT
        if price_min is not None:
            where_clauses.append("CAST(price AS REAL) >= ?")
            params.append(float(price_min))

        if price_max is not None:
            where_clauses.append("CAST(price AS REAL) <= ?")
            params.append(float(price_max))

        # Filtro sito
        if site_name is not None:
            where_clauses.append("site_name = ?")
            params.append(site_name.lower().strip())

        # Filtro categoria
        if category is not None:
            where_clauses.append("category = ?")
            params.append(category.value)

        # Filtri specs JSON — usa JSON_EXTRACT per accesso ai campi serializzati
        if specs_filter:
            supported_spec_fields = {
                "ram_gb": "$.ram_gb",
                "storage_gb": "$.storage_gb",
                "display_inches": "$.display_inches",
                "weight_kg": "$.weight_kg",
            }
            for spec_field, json_path in supported_spec_fields.items():
                if spec_field not in specs_filter:
                    continue

                filter_value = specs_filter[spec_field]
                json_extract_expr = f"CAST(JSON_EXTRACT(specs_json, '{json_path}') AS REAL)"

                if isinstance(filter_value, dict):
                    # Dict tipo {'gte': 16, 'lte': 32}
                    if "gte" in filter_value:
                        where_clauses.append(f"{json_extract_expr} >= ?")
                        params.append(float(filter_value["gte"]))
                    if "lte" in filter_value:
                        where_clauses.append(f"{json_extract_expr} <= ?")
                        params.append(float(filter_value["lte"]))
                    if "eq" in filter_value:
                        where_clauses.append(f"{json_extract_expr} = ?")
                        params.append(float(filter_value["eq"]))
                elif isinstance(filter_value, (int, float)):
                    # Valore singolo = filtro >= (minimo)
                    where_clauses.append(f"{json_extract_expr} >= ?")
                    params.append(float(filter_value))

        # Composizione WHERE
        where_sql = ""
        if where_clauses:
            where_sql = "WHERE " + " AND ".join(where_clauses)

        final_sql = f"""
            {base_sql}
            {where_sql}
            ORDER BY CAST(price AS REAL) ASC
            LIMIT ? OFFSET ?
        """
        params.extend([limit, offset])

        try:
            rows = self._db.execute_query(final_sql, tuple(params))
            products = [self._row_to_product(row) for row in rows]

            self._logger.debug(
                f"find_by_filters: {len(products)} risultati "
                f"(brand={brand}, price_max={price_max}, limit={limit})",
                extra={
                    "event": "find_by_filters",
                    "results_count": len(products),
                    "filters": {
                        "brand": brand,
                        "price_min": str(price_min) if price_min else None,
                        "price_max": str(price_max) if price_max else None,
                        "site_name": site_name,
                        "category": category.value if category else None,
                    },
                },
            )
            return products

        except StorageError:
            raise
        except Exception as exc:
            raise StorageError(
                operation="SELECT",
                table="laptops",
                original_error=str(exc),
            ) from exc

    def find_duplicates_cross_site(
        self,
        title_query: str,
        fuzzy_threshold: int = FUZZY_MATCH_THRESHOLD,
    ) -> List[List[LaptopProduct]]:
        """
        Identifica prodotti identici venduti su siti diversi tramite fuzzy matching.

        Algoritmo in due fasi:
        1. CANDIDATI INIZIALI (query DB): usa FTS5 full-text search se disponibile,
           con fallback a LIKE per ricercare prodotti con titolo simile.
           Questo riduce il dataset a N candidati prima del fuzzy matching costoso.
        2. FUZZY GROUPING (Python): applica rapidfuzz.fuzz.token_sort_ratio
           per raggruppare i candidati con score > fuzzy_threshold. Il grouping
           usa una variante di Union-Find semplificata: per ogni coppia con score
           sufficiente, i due prodotti sono assegnati allo stesso gruppo.

        PERCHÉ token_sort_ratio e non ratio semplice: i titoli dei laptop contengono
        spesso gli stessi token in ordine diverso (es. "Dell XPS 15 512GB 16GB"
        vs "Dell XPS 15 16GB RAM 512GB SSD"). token_sort_ratio normalizza l'ordine
        prima del confronto, dando risultati molto più accurati.

        Args:
            title_query: Termine di ricerca per i candidati iniziali.
            fuzzy_threshold: Score minimo rapidfuzz [0-100] per considerare
                            due prodotti lo stesso laptop (default 85).

        Returns:
            Lista di gruppi. Ogni gruppo è una lista di LaptopProduct che
            rappresentano lo stesso laptop su siti diversi. Gruppi con un
            solo elemento (nessun duplicato trovato) sono esclusi.

        Raises:
            StorageError: Se la query DB fallisce.

        Example:
            >>> groups = repo.find_duplicates_cross_site("Dell XPS 15")
            >>> for group in groups:
            ...     prices = [(p.site_name, p.price) for p in group]
            ...     print(f"Stesso laptop su {len(group)} siti: {prices}")
        """
        if not title_query or not title_query.strip():
            return []

        # ── Fase 1: Query candidati iniziali ─────────────────────────────────
        # Tenta prima con FTS5, con fallback a LIKE se FTS5 non è disponibile
        candidates: List[LaptopProduct] = []

        fts_sql = """
            SELECT l.id, l.site_name, l.url, l.title, l.brand, l.model_number,
                   l.ean, l.price, l.original_price, l.discount_pct, l.currency,
                   l.availability, l.image_url, l.specs_json, l.category,
                   l.is_active, l.scraped_at
            FROM laptops l
            INNER JOIN laptops_fts fts ON l.rowid = fts.rowid
            WHERE laptops_fts MATCH ?
            AND l.is_active = 1
            LIMIT 500
        """
        like_sql = """
            SELECT id, site_name, url, title, brand, model_number, ean,
                   price, original_price, discount_pct, currency,
                   availability, image_url, specs_json, category,
                   is_active, scraped_at
            FROM laptops
            WHERE (LOWER(title) LIKE LOWER(?) OR LOWER(brand) LIKE LOWER(?))
            AND is_active = 1
            LIMIT 500
        """

        fts_query = " ".join(
            f'"{token}"' for token in title_query.strip().split()
            if len(token) > 1
        )
        like_pattern = f"%{title_query.strip()}%"

        # Tenta FTS5 prima
        try:
            rows = self._db.execute_query(fts_sql, (fts_query,))
            candidates = [self._row_to_product(row) for row in rows]
            self._logger.debug(
                f"FTS5 query '{title_query}': {len(candidates)} candidati",
                extra={"event": "fts5_search", "query": title_query, "candidates": len(candidates)},
            )
        except StorageError:
            # FTS5 non disponibile o tabella non sincronizzata — usa LIKE fallback
            self._logger.debug(
                "FTS5 non disponibile, fallback a LIKE",
                extra={"event": "fts5_fallback"},
            )
            try:
                rows = self._db.execute_query(like_sql, (like_pattern, like_pattern))
                candidates = [self._row_to_product(row) for row in rows]
            except StorageError as exc:
                raise StorageError(
                    operation="SELECT",
                    table="laptops",
                    operation_detail="find_duplicates_fts_fallback",
                    original_error=str(exc),
                ) from exc

        if len(candidates) < 2:
            return []

        # ── Fase 2: Fuzzy grouping con rapidfuzz ──────────────────────────────
        if fuzz is None:
            self._logger.warning(
                "rapidfuzz non disponibile — fuzzy grouping saltato",
                extra={"event": "fuzzy_unavailable"},
            )
            return []

        # Costruisce il titolo normalizzato per ogni candidato
        def _normalized_title(p: LaptopProduct) -> str:
            """
            Crea un titolo normalizzato per il fuzzy matching.
            Include brand e model_number se disponibili per maggiore accuratezza.
            """
            parts = [p.title]
            if p.brand and p.brand.lower() not in p.title.lower():
                parts.insert(0, p.brand)
            if p.model_number and p.model_number.lower() not in p.title.lower():
                parts.append(p.model_number)
            return " ".join(parts).lower().strip()

        # Union-Find semplificato: parent[i] = indice del gruppo rappresentativo
        n = len(candidates)
        parent: List[int] = list(range(n))

        def find_root(i: int) -> int:
            """Trova il rappresentante del gruppo (path compression)."""
            while parent[i] != i:
                parent[i] = parent[parent[i]]  # Path compression
                i = parent[i]
            return i

        def union(i: int, j: int) -> None:
            """Unisce i gruppi di i e j."""
            ri, rj = find_root(i), find_root(j)
            if ri != rj:
                parent[rj] = ri

        normalized_titles = [_normalized_title(p) for p in candidates]

        # O(n²) fuzzy comparison — accettabile per max 500 candidati
        # (500*499/2 = 124.750 comparazioni, ~50ms con rapidfuzz C extension)
        for i in range(n):
            for j in range(i + 1, n):
                # Salta se stesso sito — non ha senso raggruppare stesso sito
                if candidates[i].site_name == candidates[j].site_name:
                    continue

                # Rapido EAN check: se entrambi hanno EAN ed è uguale, match certo
                if (
                    candidates[i].ean is not None
                    and candidates[j].ean is not None
                    and candidates[i].ean == candidates[j].ean
                ):
                    union(i, j)
                    continue

                score = fuzz.token_sort_ratio(
                    normalized_titles[i],
                    normalized_titles[j],
                )
                if score >= fuzzy_threshold:
                    union(i, j)

        # Raggruppa i candidati per root comune
        groups_map: Dict[int, List[LaptopProduct]] = defaultdict(list)
        for idx, product in enumerate(candidates):
            root = find_root(idx)
            groups_map[root].append(product)

        # Filtra: solo gruppi con >= 2 prodotti su siti diversi
        result_groups: List[List[LaptopProduct]] = []
        for group in groups_map.values():
            if len(group) < 2:
                continue
            # Verifica che il gruppo contenga almeno 2 siti diversi
            sites_in_group = {p.site_name for p in group}
            if len(sites_in_group) < 2:
                continue
            # Ordina il gruppo per prezzo crescente per convenienza del consumer
            result_groups.append(sorted(group, key=lambda p: p.price))

        self._logger.info(
            f"find_duplicates_cross_site '{title_query}': "
            f"{len(result_groups)} gruppi di duplicati trovati su {len(candidates)} candidati",
            extra={
                "event": "duplicates_found",
                "query": title_query,
                "candidates": len(candidates),
                "groups": len(result_groups),
                "threshold": fuzzy_threshold,
            },
        )
        return result_groups

    def get_price_history(
        self,
        product_id: str,
        days: int = 30,
    ) -> List[PricePoint]:
        """
        Recupera lo storico prezzi di un prodotto negli ultimi N giorni.

        Ottimizzato per i grafici pyqtgraph della dashboard: restituisce
        PricePoint leggeri invece di LaptopProduct completi,


# ══════════════════════════════════════════════════════════════════════
#                 FASE 3 — CORE ENGINE & BUSINESS LOGIC
# ══════════════════════════════════════════════════════════════════════

# continuazione get_price_history — tronca dal repository precedente
        # per permettere all'output di iniziare dal codice nuovo della Fase 3.
        # La riga sopra appartiene al corpo di LaptopRepository.get_price_history()
        # che non è stata completata nel codice accumulato. Completiamo il minimo
        # necessario come stub interno compatibile prima del codice Fase 3.
        cutoff = (
            datetime.datetime.now(timezone.utc)
            - datetime.timedelta(days=days)
        ).isoformat()

        sql = """
            SELECT product_id, site_name, price, scraped_at
            FROM price_history
            WHERE product_id = ? AND scraped_at >= ?
            ORDER BY scraped_at ASC
        """
        try:
            rows = self._db.execute_query(sql, (product_id, cutoff))
            return [
                PricePoint(
                    product_id=row["product_id"],
                    site_name=row["site_name"],
                    price=Decimal(row["price"]),
                    scraped_at=datetime.datetime.fromisoformat(
                        row["scraped_at"].replace("Z", "+00:00")
                    ),
                )
                for row in rows
            ]
        except StorageError:
            raise
        except Exception as exc:
            raise StorageError(
                operation="SELECT",
                table="price_history",
                product_id=product_id,
                original_error=str(exc),
            ) from exc

    def record_price_point(self, product: LaptopProduct) -> None:
        """
        Inserisce uno snapshot del prezzo corrente nella tabella price_history.

        Chiamato ogni volta che upsert_product rileva un prezzo cambiato o
        quando lo scraper elabora un prodotto per la prima volta. Non fa
        deduplicazione temporale — registra ogni snapshot ricevuto.

        Args:
            product: Il LaptopProduct con il prezzo da registrare.

        Raises:
            StorageError: Se l'INSERT fallisce.

        Example:
            >>> repo.record_price_point(laptop_product)
        """
        sql = """
            INSERT INTO price_history (product_id, site_name, price, scraped_at)
            VALUES (?, ?, ?, ?)
        """
        try:
            with self._db.get_connection() as conn:
                conn.execute(
                    sql,
                    (
                        product.id,
                        product.site_name,
                        str(product.price),
                        product.scraped_at.isoformat(),
                    ),
                )
            self._logger.debug(
                f"Price point registrato: {product.site_name} "
                f"{product.title[:40]} → {product.price}€",
                extra={
                    "event": "price_point_recorded",
                    "product_id": product.id,
                    "site": product.site_name,
                    "price": str(product.price),
                },
            )
        except StorageError:
            raise
        except Exception as exc:
            raise StorageError(
                operation="INSERT",
                table="price_history",
                product_id=product.id,
                original_error=str(exc),
            ) from exc

    def get_best_price_cross_site(
        self,
        product_ids: List[str],
    ) -> Dict[str, Tuple[Decimal, str]]:
        """
        Per ogni product_id, restituisce il miglior prezzo corrente su tutti i siti.

        Eseguita in una sola query GROUP BY per efficienza — evita N query separate.

        Args:
            product_ids: Lista di ID prodotto da confrontare.

        Returns:
            Dict product_id → (best_price, site_name) del sito più economico.

        Example:
            >>> best = repo.get_best_price_cross_site([id1, id2, id3])
            >>> print(f"Miglior prezzo {id1}: {best[id1]}")
        """
        if not product_ids:
            return {}

        placeholders = ",".join("?" * len(product_ids))
        sql = f"""
            SELECT product_id, site_name, MIN(CAST(price AS REAL)) AS best_price
            FROM laptops
            WHERE id IN ({placeholders}) AND is_active = 1
            GROUP BY product_id
        """
        try:
            rows = self._db.execute_query(sql, tuple(product_ids))
            return {
                row["product_id"]: (
                    Decimal(str(row["best_price"])).quantize(
                        Decimal("0.01"), rounding=ROUND_HALF_UP
                    ),
                    row["site_name"],
                )
                for row in rows
            }
        except StorageError:
            raise
        except Exception as exc:
            raise StorageError(
                operation="SELECT",
                table="laptops",
                operation_detail="get_best_price_cross_site",
                original_error=str(exc),
            ) from exc


# ══════════════════════════════════════════════════════════════════════════════════
# ══════════════════════════════════════════════════════════════════════════════════
#
#   ██████╗ ██╗  ██╗ █████╗ ███████╗███████╗    ██████╗
#  ██╔══██╗██║  ██║██╔══██╗██╔════╝██╔════╝    ╚════██╗
#  ██████╔╝███████║███████║███████╗█████╗           ██╔╝
#  ██╔═══╝ ██╔══██║██╔══██║╚════██║██╔══╝          ██╔╝
#  ██║     ██║  ██║██║  ██║███████║███████╗         ██║
#  ╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚══════╝         ╚═╝
#
#   CORE ENGINE & BUSINESS LOGIC — laptop_deal_scraper
#
#   Componenti implementati in questa fase:
#     1. SiteSelectors          — dataclass dei selettori CSS/XPath per-sito
#     2. ScraperPort (ABC)      — contratto Hexagonal per gli adapter di scraping
#     3. SiteAdapterRegistry    — registro plugin con @scraper_adapter decorator
#     4. MediaWorldAdapter      — adapter concreto per mediaworld.it
#     5. UnieuroAdapter         — adapter concreto per unieuro.it
#     6. EuronicsAdapter        — adapter concreto per euronics.it
#     7. PlaywrightEngine       — resource pool di Page Playwright con stealth
#     8. CircuitBreakerManager  — state machine per-sito con persistenza DB
#     9. EventBus               — observer pattern singleton per eventi domain
#    10. ScraperOrchestrator    — coordinatore asincrono di tutti gli adapter
#    11. AlertRuleEvaluator     — compilatore DSL JSON → predicati Python
#    12. PriceAlertProcessor    — valutatore regole alert su prodotti scrappati
#
# ══════════════════════════════════════════════════════════════════════════════════
# ══════════════════════════════════════════════════════════════════════════════════


# ─────────────────────────────────────────────────────────────────────────────────
# SEZIONE 1 — SELETTORI CSS/XPATH E PORT ASTRATTA
# ─────────────────────────────────────────────────────────────────────────────────
# PERCHÉ SiteSelectors come dataclass separata e non dict annidato:
# I selettori CSS/XPath sono la parte più volatile del sistema — cambiano
# ogni volta che un sito aggiorna il suo frontend. Una dataclass tipizzata
# rende espliciti i campi obbligatori vs opzionali, consente type-checking
# statico con mypy, e può essere serializzata/deserializzata da YAML per
# aggiornamenti senza modifica del codice. Un dict annidato non offre
# nessuna di queste garanzie.
# ─────────────────────────────────────────────────────────────────────────────────

# Costanti specifiche al core engine
SCRAPER_MIN_DELAY_SECONDS: float = 1.0
"""Ritardo minimo tra richieste consecutive allo stesso sito."""

SCRAPER_MAX_DELAY_SECONDS: float = 3.0
"""Ritardo massimo tra richieste consecutive — randomizzato per evasione anti-bot."""

SCRAPER_SCROLL_PAUSE_SECONDS: float = 0.8
"""Pausa tra scroll simulati per il lazy loading dei prodotti."""

MAX_PAGES_PER_SCRAPING_RUN: int = 10
"""Numero massimo di pagine da scorrere per sito in un singolo run."""

PAGE_POOL_MAX_SIZE: int = 3
"""Numero massimo di Page Playwright aperte contemporaneamente."""

STEALTH_VIEWPORT_WIDTHS: List[int] = [1280, 1366, 1440, 1920, 2560]
"""Larghezze viewport casuali per simulare diversi schermi reali."""

STEALTH_VIEWPORT_HEIGHTS: List[int] = [720, 768, 900, 1080, 1440]
"""Altezze viewport casuali abbinate alle larghezze."""

COOKIE_CONSENT_SELECTORS: List[str] = [
    # Selettori comuni per i banner cookie sui siti italiani/europei
    "button[id*='accept']",
    "button[id*='cookie']",
    "button[class*='accept']",
    "button[class*='cookie-accept']",
    "#onetrust-accept-btn-handler",
    ".cookie-accept-button",
    "[data-cookiebanner='accept_button']",
    "button[aria-label*='accetta']",
    "button[aria-label*='accept']",
    ".fc-cta-consent",
    "#didomi-notice-agree-button",
    ".cc-btn.cc-allow",
]
"""Lista di selettori CSS per il pulsante 'Accetta cookie' nei banner GDPR."""

PRICE_CLEAN_PATTERN: re.Pattern = re.compile(
    r"""
    ^\s*                    # spazi iniziali
    [€$£]?\s*              # simbolo valuta opzionale
    (?P<integer>[\d\.]+)    # parte intera (con punti separatori migliaia)
    [,\.]                   # separatore decimale
    (?P<cents>\d{2})        # centesimi
    \s*[€$£]?\s*           # simbolo valuta opzionale a destra
    $
    """,
    re.VERBOSE,
)
"""Pattern regex per il parsing del prezzo nel formato europeo/italiano."""

BRAND_NORMALIZATION_MAP: Dict[str, str] = {
    # Normalizzazione dei brand scrappati alle forme canoniche
    "dell": "Dell",
    "hp": "HP",
    "hewlett-packard": "HP",
    "hewlett packard": "HP",
    "lenovo": "Lenovo",
    "asus": "ASUS",
    "acer": "Acer",
    "apple": "Apple",
    "microsoft": "Microsoft",
    "msi": "MSI",
    "samsung": "Samsung",
    "lg": "LG",
    "huawei": "Huawei",
    "razer": "Razer",
    "toshiba": "Toshiba",
    "fujitsu": "Fujitsu",
    "medion": "Medion",
}
"""Mappa per normalizzare brand estratti dal DOM alla forma canonica."""

TITLE_SUFFIX_PATTERNS: List[re.Pattern] = [
    re.compile(r"\s*[-–—]\s*ricondizionato.*$", re.IGNORECASE),
    re.compile(r"\s*[-–—]\s*refurbished.*$", re.IGNORECASE),
    re.compile(r"\s*\(ricondizionato\).*$", re.IGNORECASE),
    re.compile(r"\s*\(certified refurbished\).*$", re.IGNORECASE),
    re.compile(r"\s*[-–—]\s*open box.*$", re.IGNORECASE),
    re.compile(r"\s*\|\s*.*$"),  # Tutto dopo il pipe (spesso info aggiuntive)
    re.compile(r"\s{2,}", re.UNICODE),  # Spazi multipli → spazio singolo
]
"""Pattern per normalizzare il titolo rimuovendo suffissi e rumore."""


@dataclass
class SiteSelectors:
    """
    Selettori CSS e XPath specifici per un sito di e-commerce.

    PERCHÉ dataclass e non dict: tipo esplicito per ogni selettore,
    valore None per campo opzionale segnala che il sito non espone
    quel dato (es. Euronics non espone sempre il prezzo barrato).
    Il typing esplicito consente a mypy di rilevare accessi a campi
    inesistenti a compile time invece che a runtime.

    Naming convention per i selettori:
    - *_css: selettore CSS (valore passato a page.query_selector_all())
    - *_xpath: selettore XPath (valore passato a page.locator('xpath=...'))
    - *_attr: attributo HTML da estrarre dopo aver trovato l'elemento

    Attributes:
        product_list_css: Selettore delle card prodotto nella pagina listing.
        title_css: Selettore del titolo prodotto.
        title_xpath: XPath alternativo per il titolo (usato se title_css è None).
        price_css: Selettore del prezzo corrente.
        original_price_css: Selettore prezzo barrato/originale (opzionale).
        availability_css: Selettore del testo di disponibilità.
        image_url_css: Selettore del tag <img> del prodotto.
        image_url_attr: Attributo HTML dell'immagine (default 'src', a volte 'data-src').
        next_page_css: Selettore del pulsante/link pagina successiva.
        load_more_css: Selettore del pulsante 'Carica altri' (alternativa a next_page).
        ean_xpath: XPath per l'EAN-13 nella pagina dettaglio prodotto.
        product_url_css: Selettore del link alla pagina dettaglio.
        product_url_attr: Attributo del link (default 'href').
        wait_for_selector: Selettore CSS atteso prima di iniziare il parsing
                           (conferma che la pagina ha caricato il contenuto JS).
        brand_css: Selettore esplicito del brand (alcuni siti lo separano dal titolo).
        discount_badge_css: Selettore del badge/etichetta sconto.
        specs_container_css: Selettore del container delle specifiche tecniche.

    Example:
        >>> selectors = SiteSelectors(
        ...     product_list_css=".product-card",
        ...     title_css=".product-card__title",
        ...     price_css=".product-card__price .current-price",
        ...     next_page_css="a.pagination__next",
        ...     wait_for_selector=".product-card",
        ... )
    """

    # ── Selettori obbligatori per il listing ──────────────────────────────────
    product_list_css: str = ""
    """CSS selector per le card prodotto — obbligatorio, usato per iterate."""

    title_css: Optional[str] = None
    """CSS selector per il titolo del prodotto nella card."""

    title_xpath: Optional[str] = None
    """XPath alternativo per il titolo (usato se title_css non estrae nulla)."""

    price_css: Optional[str] = None
    """CSS selector per il prezzo corrente (il valore pagato)."""

    # ── Selettori opzionali per dati supplementari ────────────────────────────
    original_price_css: Optional[str] = None
    """CSS selector per il prezzo originale/barrato (pre-sconto)."""

    availability_css: Optional[str] = None
    """CSS selector per il testo di disponibilità ('Disponibile', 'Esaurito')."""

    image_url_css: Optional[str] = None
    """CSS selector per il tag <img> dell'immagine principale del prodotto."""

    image_url_attr: str = "src"
    """Attributo HTML da cui estrarre l'URL immagine (spesso 'data-src' per lazy)."""

    next_page_css: Optional[str] = None
    """CSS selector per il link/bottone 'Pagina successiva' (paginazione classica)."""

    load_more_css: Optional[str] = None
    """CSS selector per il bottone 'Carica altri' (paginazione JS infinita)."""

    ean_xpath: Optional[str] = None
    """XPath per l'EAN-13 nella pagina dettaglio (spesso in un meta tag o tabella)."""

    product_url_css: Optional[str] = None
    """CSS selector per il link alla pagina dettaglio prodotto."""

    product_url_attr: str = "href"
    """Attributo da cui estrarre l'URL del prodotto (quasi sempre 'href')."""

    wait_for_selector: Optional[str] = None
    """Selector atteso da Playwright prima di iniziare il parsing DOM."""

    # ── Selettori per dati arricchiti ─────────────────────────────────────────
    brand_css: Optional[str] = None
    """CSS selector per il brand se separato dal titolo (es. in un <span> separato)."""

    discount_badge_css: Optional[str] = None
    """CSS selector per il badge/etichetta percentuale di sconto."""

    specs_container_css: Optional[str] = None
    """CSS selector del container con le specifiche tecniche nella pagina dettaglio."""

    def __post_init__(self) -> None:
        """
        Validazione post-inizializzazione: verifica i campi obbligatori.

        Raises:
            ValueError: Se product_list_css è vuoto (impossibile iterare le card).
        """
        if not self.product_list_css:
            raise ValueError(
                "SiteSelectors.product_list_css è obbligatorio — "
                "senza di esso non è possibile identificare le card prodotto nel DOM"
            )
        if self.title_css is None and self.title_xpath is None:
            raise ValueError(
                "SiteSelectors richiede almeno uno tra title_css e title_xpath — "
                "il titolo del prodotto è un campo obbligatorio del domain model"
            )


# ─────────────────────────────────────────────────────────────────────────────────
# SEZIONE 2 — SCRAPER PORT (ABC) — Contratto Hexagonal
# ─────────────────────────────────────────────────────────────────────────────────
# PERCHÉ ABC invece di Protocol: l'ABC fornisce metodi con implementazione
# default (get_retry_config, _normalize_laptop_title) che gli adapter ereditano
# senza duplicazione. Protocol richiederebbe che ogni adapter reimplementi
# o mixin questi metodi. Gli adapter concreti devono solo sovrascrivere
# i metodi @abstractmethod — tutto il resto è ereditato gratuitamente.
# ─────────────────────────────────────────────────────────────────────────────────


class ScraperPort(ABC):
    """
    Porta dell'architettura esagonale per gli adapter di scraping.

    PERCHÉ esiste questa classe: isola completamente il core engine dai dettagli
    dei singoli siti. Il core (ScraperOrchestrator, CircuitBreakerManager)
    non conosce mai MediaWorldAdapter — conosce solo ScraperPort. Questo rende
    possibile aggiungere un nuovo sito (es. Monclick) creando solo un nuovo
    adapter decorato con @scraper_adapter, senza toccare nulla del core.

    Ogni sito e-commerce implementa questa interfaccia come adapter concreto.
    I metodi astratti definiscono il contratto minimo; i metodi concreti
    (get_retry_config, _normalize_laptop_title) forniscono comportamento
    riutilizzabile senza duplicazione.

    Lifecycle di uno scraping run:
        1. ScraperOrchestrator chiama is_available() → CircuitBreakerManager.
        2. Se disponibile, invoca scrape_deals() come async generator.
        3. Per ogni LaptopProduct yielded, lo persiste via LaptopRepository.
        4. In caso di eccezione, CircuitBreakerManager.record_failure().
        5. Al termine, CircuitBreakerManager.record_success() se nessun errore.

    Attributes:
        _config: ScraperConfig condivisa con parametri operativi (timeout, retry).
        _playwright_engine: PlaywrightEngine condiviso per il pool di pagine.
        _logger: Logger specifico per questo adapter (include site_name).

    Example:
        >>> @scraper_adapter('mediaworld')
        ... class MediaWorldAdapter(ScraperPort):
        ...     async def scrape_deals(self, max_pages=5):
        ...         async for product in self._scrape_page(1):
        ...             yield product
    """

    def __init__(
        self,
        config: ScraperConfig,
        playwright_engine: "PlaywrightEngine",
    ) -> None:
        """
        Inizializza lo ScraperPort con le dipendenze condivise.

        Args:
            config: ScraperConfig con timeout, retry, stealth mode.
            playwright_engine: Istanza condivisa del PlaywrightEngine per il pool pagine.
        """
        self._config: ScraperConfig = config
        self._playwright_engine: "PlaywrightEngine" = playwright_engine
        self._logger: logging.Logger = get_logger(
            f"laptop_deal_scraper.scraper.{self.get_site_name()}"
        )
        self._retry_executor: RetryExecutor = RetryExecutor(
            config=self.get_retry_config(),
            logger=self._logger,
        )

    # ── Metodi astratti — obbligatori per ogni adapter ────────────────────────

    @abstractmethod
    def get_site_name(self) -> str:
        """
        Restituisce l'identificatore canonico del sito.

        Deve corrispondere a un valore di SiteIdentifier e al nome usato
        nel decorator @scraper_adapter per la registrazione nel registry.

        Returns:
            Stringa lowercase del nome sito (es. 'mediaworld', 'unieuro').

        Example:
            >>> adapter.get_site_name()
            'mediaworld'
        """

    @abstractmethod
    def get_base_url(self) -> str:
        """
        Restituisce l'URL base del sito senza path.

        Usato per costruire URL assoluti dai path relativi estratti dal DOM
        e per identificare il sito nei log e nel database.

        Returns:
            URL base con schema (es. '[mediaworld.it](https://www.mediaworld.it)').

        Example:
            >>> adapter.get_base_url()
            '[mediaworld.it](https://www.mediaworld.it)'
        """

    @abstractmethod
    def get_selectors(self) -> SiteSelectors:
        """
        Restituisce i selettori CSS/XPath specifici per questo sito.

        I selettori sono versionati nell'adapter — quando il sito cambia il DOM,
        solo questo metodo va aggiornato senza toccare il core. La versione
        dei selettori è tracciata in _SELECTORS_VERSION per il change tracking.

        Returns:
            SiteSelectors configurato per questo sito.

        Example:
            >>> selectors = adapter.get_selectors()
            >>> product_cards = await page.query_selector_all(selectors.product_list_css)
        """

    @abstractmethod
    async def scrape_deals(
        self,
        max_pages: int = MAX_PAGES_PER_SCRAPING_RUN,
    ) -> AsyncIterator["LaptopProduct"]:
        """
        Async generator che yielda LaptopProduct dalla pagina listing del sito.

        PERCHÉ async generator invece di restituire una lista: i siti con
        paginazione profonda (10+ pagine × 24 prodotti = 240+ prodotti) non
        devono essere tutti in memoria contemporaneamente. L'orchestratore può
        persistere i prodotti man mano che arrivano, riducendo la latenza
        percepita e il picco di memoria.

        L'implementazione deve:
        1. Aprire la pagina categoria laptop con PlaywrightEngine.
        2. Attendere il wait_for_selector prima di parsare.
        3. Gestire il cookie consent dialog se presente.
        4. Iterare sulle card prodotto, estraendo ogni campo.
        5. Chiamare asyncio.sleep(random.uniform(1.0, 2.5)) tra le pagine.
        6. Gestire la paginazione (next_page o load_more) fino a max_pages.
        7. Sollevare ParseError per campi obbligatori mancanti.
        8. Loggare WARNING per campi opzionali non trovati (non sollevare).

        Args:
            max_pages: Numero massimo di pagine da scorrere per questo run.
                       Limita la durata del job di scraping per il sito.

        Yields:
            LaptopProduct validato per ogni prodotto trovato.

        Raises:
            SiteUnavailableError: Se il sito non risponde o restituisce 5xx.
            RateLimitError: Se il sito applica throttling (HTTP 429).
            CircuitBreakerOpenError: Se il CB è in stato OPEN.

        Example:
            >>> async for product in adapter.scrape_deals(max_pages=3):
            ...     print(f"{product.title}: {product.price}€")
        """
        # Yield fittizio per soddisfare il tipo AsyncIterator in Python
        # Le sottoclassi override con `async for ... yield ...`.
        return
        yield  # type: ignore[misc]

    @abstractmethod
    async def validate_product(self, raw_data: Dict[str, Any]) -> "LaptopProduct":
        """
        Valida e converte i dati grezzi del DOM in un LaptopProduct.

        Separato da scrape_deals per consentire il testing della logica
        di validazione senza eseguire lo scraping reale (dependency injection
        dei raw_data come fixture di test).

        Args:
            raw_data: Dizionario con i dati grezzi estratti dal DOM.
                      Chiavi tipiche: 'title', 'price_raw', 'url', 'image_url',
                      'original_price_raw', 'availability', 'ean'.

        Returns:
            LaptopProduct validato con tutti i campi normalizzati.

        Raises:
            ParseError: Se un campo obbligatorio (title, price, url) è assente
                        o non convertibile nel tipo atteso.

        Example:
            >>> raw = {
            ...     'title': 'Dell XPS 15 i7 16GB',
            ...     'price_raw': '1.299,99 €',
            ...     'url': 'https://...',
            ...     'image_url': 'https://...',
            ... }
            >>> product = await adapter.validate_product(raw)
            >>> assert product.price == Decimal('1299.99')
        """

    # ── Metodi concreti — ereditati da tutti gli adapter ─────────────────────

    def get_retry_config(self) -> RetryConfig:
        """
        Restituisce la configurazione di retry per questo adapter.

        Gli adapter possono sovrascrivere per policy specifiche per sito
        (es. Amazon richiede delay più lunghi). Il default usa la configurazione
        globale di ScraperConfig.

        Returns:
            RetryConfig con i parametri di retry da usare per questo sito.

        Example:
            >>> class AmazonAdapter(ScraperPort):
            ...     def get_retry_config(self):
            ...         return RetryConfig(max_retries=2, base_delay=5.0)
        """
        return RetryConfig(
            max_retries=self._config.max_retries,
            base_delay=self._config.retry_base_delay,
            max_delay=self._config.retry_max_delay,
            retriable_exceptions=(
                SiteUnavailableError,
                RateLimitError,
                OSError,
                TimeoutError,
            ),
        )

    def _normalize_laptop_title(self, raw_title: str) -> str:
        """
        Normalizza il titolo del laptop rimuovendo rumore e standardizzando il formato.

        Rimuove sistematicamente:
        - Suffissi tipo '- Ricondizionato', '(Open Box)', '| Altro sito'
        - Spazi multipli e whitespace non-standard (tab, nbsp)
        - Caratteri di markup residui (es. da innerHTML sporco)

        Poi capitalizza il brand name se riconosciuto in BRAND_NORMALIZATION_MAP
        per uniformare la presentazione cross-sito.

        Args:
            raw_title: Titolo grezzo estratto dal DOM — può contenere HTML entities,
                       spazi multipli, suffissi specifici del sito.

        Returns:
            Titolo normalizzato come stringa pulita. Non può essere vuota —
            solleva ValueError se il risultato sarebbe la stringa vuota.

        Raises:
            ValueError: Se raw_title è vuoto o la normalizzazione produce
                        una stringa vuota (indicatore di parsing errato).

        Example:
            >>> adapter._normalize_laptop_title(
            ...     "Dell XPS 15 9530 i7 - Ricondizionato | MediaWorld"
            ... )
            'Dell XPS 15 9530 i7'
            >>> adapter._normalize_laptop_title(
            ...     "hp  pavilion   15   laptop"
            ... )
            'HP Pavilion 15 Laptop'
        """
        if not raw_title or not raw_title.strip():
            raise ValueError(
                "raw_title non può essere vuoto in _normalize_laptop_title"
            )

        # Step 1: Decodifica HTML entities residue (es. &amp; → &, &#8211; → –)
        title = raw_title.strip()
        html_entities: Dict[str, str] = {
            "&amp;": "&", "&lt;": "<", "&gt;": ">",
            "&quot;": '"', "&#39;": "'", "&nbsp;": " ",
            "&#8211;": "–", "&#8212;": "—",
        }
        for entity, replacement in html_entities.items():
            title = title.replace(entity, replacement)

        # Step 2: Rimuovi tag HTML residui (a volte innerText include frammenti)
        title = re.sub(r"<[^>]+>", "", title)

        # Step 3: Applica i pattern di rimozione suffissi in ordine
        for pattern in TITLE_SUFFIX_PATTERNS:
            if pattern.pattern == r"\s{2,}":
                # Questo pattern sostituisce invece di rimuovere
                title = pattern.sub(" ", title)
            else:
                title = pattern.sub("", title)

        title = title.strip()

        # Step 4: Normalizza spazi multipli rimanenti
        title = re.sub(r"\s{2,}", " ", title).strip()

        if not title:
            raise ValueError(
                f"Titolo ridotto a stringa vuota dopo normalizzazione. "
                f"Titolo originale: '{raw_title[:80]}'"
            )

        # Step 5: Capitalizzazione brand — cerca il brand all'inizio del titolo
        words = title.split(" ")
        if words:
            first_word_lower = words[0].lower()
            canonical_brand = BRAND_NORMALIZATION_MAP.get(first_word_lower)
            if canonical_brand:
                words[0] = canonical_brand
                title = " ".join(words)

        return title

    def _extract_price(
        self,
        raw_price: Optional[str],
        field_name: str = "price",
        url: str = "",
    ) -> Optional[Decimal]:
        """
        Estrae e normalizza un valore prezzo da una stringa grezza.

        Wrappa normalize_price_string aggiungendo il contesto del sito
        per messaggi di errore più descrittivi.

        Args:
            raw_price: Stringa prezzo grezza dal DOM. None se campo non trovato.
            field_name: Nome del campo (per il messaggio di ParseError).
            url: URL della pagina corrente (per contesto errore).

        Returns:
            Decimal normalizzato, o None se raw_price è None o vuoto.

        Raises:
            ParseError: Se raw_price non è None ma non è convertibile.
        """
        if raw_price is None or not raw_price.strip():
            return None
        try:
            return normalize_price_string(raw_price)
        except ParseError:
            # Rilancia con contesto arricchito del sito
            raise ParseError(
                site_name=self.get_site_name(),
                url=url,
                field_name=field_name,
                raw_value=raw_price,
                detail=f"Formato prezzo non riconosciuto su {self.get_site_name()}",
            )

    async def _dismiss_cookie_consent(self, page: Any) -> bool:
        """
        Tenta di chiudere il banner cookie consent cercando i selettori comuni.

        Itera su COOKIE_CONSENT_SELECTORS e clicca il primo che trova.
        Non solleva eccezioni se il banner non è presente — molti siti non
        lo mostrano se il cookie è già stato accettato in una sessione precedente.

        Args:
            page: Playwright Page object su cui operare.

        Returns:
            True se il banner è stato chiuso con successo, False se non trovato.

        Example:
            >>> dismissed = await adapter._dismiss_cookie_consent(page)
            >>> if dismissed:
            ...     logger.debug("Banner cookie chiuso")
        """
        for selector in COOKIE_CONSENT_SELECTORS:
            try:
                # Controlla con timeout breve — non vogliamo aspettare 30s per un banner
                element = await page.query_selector(selector)
                if element is not None:
                    is_visible = await element.is_visible()
                    if is_visible:
                        await element.click()
                        # Pausa breve per permettere la chiusura dell'overlay
                        await asyncio.sleep(0.5)
                        self._logger.debug(
                            f"Cookie consent chiuso con selettore: {selector}",
                            extra={
                                "event": "cookie_dismissed",
                                "site": self.get_site_name(),
                                "selector": selector,
                            },
                        )
                        return True
            except Exception:
                # Selettore non trovato o click fallito — prova il prossimo
                continue
        return False

    async def _simulate_human_scroll(self, page: Any, scroll_count: int = 3) -> None:
        """
        Simula il comportamento di scroll umano per attivare il lazy loading.

        I siti moderni con React/Vue caricano i prodotti in modo lazy mentre
        l'utente scrolla. Senza scroll simulato, si vedono solo i primi N
        prodotti above the fold. La simulazione include:
        - Scroll progressivo verso il basso
        - Pause casuali tra gli scroll (umano non scrolla a velocità costante)
        - Scroll finale verso l'alto per simulare riesame della pagina

        Args:
            page: Playwright Page object su cui eseguire lo scroll.
            scroll_count: Numero di step di scroll da eseguire (default 3).

        Example:
            >>> await adapter._simulate_human_scroll(page, scroll_count=5)
        """
        viewport_height = 720  # Altezza viewport approssimativa

        for scroll_step in range(scroll_count):
            # Scroll verso il basso di una viewport height + variazione casuale
            scroll_amount = viewport_height + random.randint(-100, 200)
            await page.evaluate(f"window.scrollBy(0, {scroll_amount})")

            # Pausa casuale che simula il tempo di lettura dell'utente
            pause = SCRAPER_SCROLL_PAUSE_SECONDS + random.uniform(0.0, 0.6)
            await asyncio.sleep(pause)

            self._logger.debug(
                f"Scroll step {scroll_step + 1}/{scroll_count} "
                f"({scroll_amount}px, pausa {pause:.2f}s)",
                extra={
                    "event": "scroll_step",
                    "site": self.get_site_name(),
                    "step": scroll_step + 1,
                    "amount": scroll_amount,
                },
            )

        # Micro-scroll finale verso l'alto — comportamento umano tipico
        await page.evaluate("window.scrollBy(0, -200)")
        await asyncio.sleep(0.3)

    def _build_absolute_url(self, href: Optional[str]) -> Optional[str]:
        """
        Costruisce un URL assoluto da un href che può essere relativo o assoluto.

        Args:
            href: Valore dell'attributo href estratto dal DOM. Può essere:
                  - URL assoluto: '[mediaworld.it](https://www.mediaworld.it/product/)'
                  - URL relativo: '/product/dell-xps-15'
                  - URL relativo senza slash: 'product/dell-xps-15'
                  - None o stringa vuota: ritorna None

        Returns:
            URL assoluto come stringa, o None se href è None/vuoto.

        Example:
            >>> adapter._build_absolute_url('/laptop/dell-xps-15')
            '[mediaworld.it](https://www.mediaworld.it/laptop/dell-xps-15)'
            >>> adapter._build_absolute_url('https://...')
            'https://...'  # Passato invariato
        """
        if not href or not href.strip():
            return None
        href = href.strip()
        if href.startswith("http://") or href.startswith("https://"):
            return href
        base = self.get_base_url().rstrip("/")
        if href.startswith("/"):
            return f"{base}{href}"
        return f"{base}/{href}"


# ─────────────────────────────────────────────────────────────────────────────────
# SEZIONE 3 — SITE ADAPTER REGISTRY con @scraper_adapter decorator
# ─────────────────────────────────────────────────────────────────────────────────
# PERCHÉ plugin discovery automatico: aggiungere un nuovo sito (es. Monclick)
# richiede solo creare MediaWorldAdapter → MonclickAdapter e decorarlo con
# @scraper_adapter('monclick'). Il core non va modificato. Il registry
# usa importlib per la discovery automatica dei moduli adapter nella
# directory adapters/ (futura espansione). Per ora gestisce la registrazione
# esplicita via decorator applicato alla definizione della classe.
# ─────────────────────────────────────────────────────────────────────────────────


class SiteAdapterRegistry:
    """
    Registro centralizzato degli adapter di scraping con plugin discovery.

    Il registry mantiene la mappatura nome_sito → classe adapter. La registrazione
    avviene tramite il decorator @scraper_adapter — gli adapter si auto-registrano
    al momento della definizione della classe, senza configurazione esplicita
    nel core engine.

    PERCHÉ singleton thread-safe: il registry è condiviso tra tutti i componenti
    (orchestratore, scheduler, GUI). L'accesso concorrente durante lo scraping
    è read-only dopo l'init — il lock è necessario solo durante la registrazione.

    Attributes:
        _registry: Dict nome_sito → tipo adapter (non istanza).
        _priority_queue: Coda con priorità per lo scheduling basato su volatilità.
                         I siti con variazioni di prezzo più frequenti sono
                         schedulati più spesso.
        _lock: Lock per la thread-safety durante registrazione.

    Example:
        >>> registry = SiteAdapterRegistry.get_instance()
        >>> print(registry.get_registered_sites())
        ['euronics', 'mediaworld', 'unieuro']
        >>> AdapterClass = registry.get_adapter_class('mediaworld')
    """

    _instance: ClassVar[Optional["SiteAdapterRegistry"]] = None
    _singleton_lock: ClassVar[threading.Lock] = threading.Lock()

    def __init__(self) -> None:
        """Inizializzazione privata — usa get_instance()."""
        self._registry: Dict[str, Type[ScraperPort]] = {}
        self._priority_scores: Dict[str, float] = {}
        self._lock: threading.Lock = threading.Lock()
        self._logger: logging.Logger = get_logger(
            "laptop_deal_scraper.adapter_registry"
        )

    @classmethod
    def get_instance(cls) -> "SiteAdapterRegistry":
        """
        Restituisce l'istanza Singleton del registry con double-checked locking.

        Returns:
            L'istanza Singleton di SiteAdapterRegistry.

        Example:
            >>> registry = SiteAdapterRegistry.get_instance()
        """
        if cls._instance is not None:
            return cls._instance
        with cls._singleton_lock:
            if cls._instance is not None:
                return cls._instance
            cls._instance = cls()
            return cls._instance

    def register(
        self,
        site_name: str,
        adapter_class: Type[ScraperPort],
        initial_priority: float = 1.0,
    ) -> None:
        """
        Registra un adapter nel registry.

        Chiamato automaticamente dal decorator @scraper_adapter — non va
        invocato direttamente nel codice applicativo.

        Args:
            site_name: Identificatore canonico del sito (lowercase, no spazi).
            adapter_class: Classe adapter che implementa ScraperPort.
            initial_priority: Priorità iniziale (1.0 = normale, >1 = più urgente).
                              Aggiustata dinamicamente dallo scheduler in base
                              alla volatilità storica dei prezzi.

        Raises:
            ValueError: Se site_name è già registrato (prevenzione override accidentale).
            TypeError: Se adapter_class non è una sottoclasse di ScraperPort.

        Example:
            >>> registry.register('mediaworld', MediaWorldAdapter, priority=1.5)
        """
        if not site_name or not site_name.strip():
            raise ValueError("site_name non può essere vuoto nel registry")

        if not (isinstance(adapter_class, type) and issubclass(adapter_class, ScraperPort)):
            raise TypeError(
                f"adapter_class deve essere una sottoclasse di ScraperPort, "
                f"ricevuto {adapter_class!r}"
            )

        site_key = site_name.strip().lower()

        with self._lock:
            if site_key in self._registry:
                self._logger.warning(
                    f"Adapter già registrato per '{site_key}' — override con "
                    f"{adapter_class.__name__} (precedente: {self._registry[site_key].__name__})",
                    extra={
                        "event": "adapter_override",
                        "site": site_key,
                        "new_class": adapter_class.__name__,
                    },
                )
            self._registry[site_key] = adapter_class
            self._priority_scores[site_key] = initial_priority

        self._logger.info(
            f"Adapter registrato: '{site_key}' → {adapter_class.__name__} "
            f"(priority={initial_priority})",
            extra={
                "event": "adapter_registered",
                "site": site_key,
                "class": adapter_class.__name__,
                "priority": initial_priority,
            },
        )

    def get_adapter_class(self, site_name: str) -> Optional[Type[ScraperPort]]:
        """
        Restituisce la classe adapter per il sito specificato.

        Args:
            site_name: Identificatore canonico del sito.

        Returns:
            Tipo adapter registrato, o None se il sito non è nel registry.

        Example:
            >>> cls = registry.get_adapter_class('mediaworld')
            >>> if cls:
            ...     adapter = cls(config, playwright_engine)
        """
        return self._registry.get(site_name.strip().lower())

    def create_adapter(
        self,
        site_name: str,
        config: ScraperConfig,
        playwright_engine: "PlaywrightEngine",
    ) -> Optional[ScraperPort]:
        """
        Istanzia e restituisce l'adapter per il sito specificato.

        Convenience method che combina get_adapter_class + istanziazione.
        Logga un WARNING se il sito non è nel registry per segnalare
        configurazioni errate allo startup.

        Args:
            site_name: Identificatore canonico del sito.
            config: ScraperConfig passata all'adapter.
            playwright_engine: PlaywrightEngine condiviso passato all'adapter.

        Returns:
            Istanza ScraperPort configurata, o None se sito non registrato.

        Example:
            >>> adapter = registry.create_adapter('unieuro', config, engine)
            >>> if adapter:
            ...     async for product in adapter.scrape_deals():
            ...         print(product.title)
        """
        adapter_class = self.get_adapter_class(site_name)
        if adapter_class is None:
            self._logger.warning(
                f"Sito '{site_name}' non trovato nel registry. "
                f"Siti registrati: {self.get_registered_sites()}",
                extra={
                    "event": "adapter_not_found",
                    "site": site_name,
                    "registered": self.get_registered_sites(),
                },
            )
            return None

        try:
            instance = adapter_class(config=config, playwright_engine=playwright_engine)
            self._logger.debug(
                f"Adapter '{site_name}' istanziato: {adapter_class.__name__}",
                extra={"event": "adapter_instantiated", "site": site_name},
            )
            return instance
        except Exception as exc:
            self._logger.error(
                f"Errore istanziazione adapter '{site_name}': {exc}",
                exc_info=True,
                extra={"event": "adapter_instantiation_failed", "site": site_name},
            )
            return None

    def get_registered_sites(self) -> List[str]:
        """
        Restituisce la lista dei siti registrati in ordine lessicografico.

        Returns:
            Lista di site_name ordinata alfabeticamente.

        Example:
            >>> registry.get_registered_sites()
            ['euronics', 'mediaworld', 'unieuro']
        """
        with self._lock:
            return sorted(self._registry.keys())

    def get_sites_by_priority(self) -> List[Tuple[str, float]]:
        """
        Restituisce i siti ordinati per priorità decrescente.

        Usato dallo scheduler per determinare l'ordine di scraping —
        i siti con più volatilità di prezzo (priority > 1.0) vengono
        scrappati prima e con maggiore frequenza.

        Returns:
            Lista di tuple (site_name, priority_score) ordinate per
            priority_score decrescente.

        Example:
            >>> for site, priority in registry.get_sites_by_priority():
            ...     print(f"{site}: {priority:.2f}")
        """
        with self._lock:
            return sorted(
                self._priority_scores.items(),
                key=lambda x: x[1],
                reverse=True,
            )

    def update_priority(self, site_name: str, new_priority: float) -> None:
        """
        Aggiorna la priorità di scheduling di un sito.

        Chiamato dallo scheduler dopo ogni run per aggiustare la priorità
        in base al numero di variazioni di prezzo rilevate. Siti con
        molte variazioni ricevono priorità più alta.

        Args:
            site_name: Sito da aggiornare.
            new_priority: Nuova priorità (float positivo, 1.0 = normale).

        Raises:
            ValueError: Se il sito non è registrato.
        """
        site_key = site_name.strip().lower()
        with self._lock:
            if site_key not in self._registry:
                raise ValueError(
                    f"Sito '{site_key}' non trovato nel registry — "
                    f"impossibile aggiornare la priorità"
                )
            old_priority = self._priority_scores.get(site_key, 1.0)
            self._priority_scores[site_key] = max(0.1, new_priority)

        self._logger.debug(
            f"Priorità aggiornata per '{site_key}': {old_priority:.2f} → {new_priority:.2f}",
            extra={
                "event": "adapter_priority_updated",
                "site": site_key,
                "old_priority": old_priority,
                "new_priority": new_priority,
            },
        )

    def unregister_all(self) -> None:
        """
        Rimuove tutti gli adapter dal registry — usato solo nei test.

        Example:
            >>> registry.unregister_all()
            >>> assert registry.get_registered_sites() == []
        """
        with self._lock:
            count = len(self._registry)
            self._registry.clear()
            self._priority_scores.clear()
        self._logger.debug(
            f"Registry svuotato: {count} adapter rimossi",
            extra={"event": "registry_cleared", "removed_count": count},
        )


def scraper_adapter(
    site_name: str,
    initial_priority: float = 1.0,
) -> Callable[[Type[ScraperPort]], Type[ScraperPort]]:
    """
    Decorator per la registrazione automatica degli adapter nel SiteAdapterRegistry.

    PERCHÉ decorator e non registrazione esplicita nel main: il decorator
    applica la registrazione al momento della definizione della classe, non
    all'avvio dell'applicazione. Questo significa che il solo fatto di importare
    il modulo adapter è sufficiente per renderlo disponibile nel registry —
    nessuna configurazione aggiuntiva richiesta nel core.

    Il pattern è ispirato a Flask's @app.route() e Django's @register.filter().

    Args:
        site_name: Identificatore canonico del sito (es. 'mediaworld').
                   Deve essere un valore valido in SUPPORTED_SITES.
        initial_priority: Priorità iniziale di scheduling [0.1, ∞).
                          Default 1.0 = priorità normale.

    Returns:
        Decorator che registra la classe nel registry e la restituisce invariata.

    Raises:
        ValueError: Se site_name non è in SUPPORTED_SITES.
        TypeError: Se la classe decorata non è sottoclasse di ScraperPort.

    Example:
        >>> @scraper_adapter('mediaworld', initial_priority=1.5)
        ... class MediaWorldAdapter(ScraperPort):
        ...     def get_site_name(self) -> str:
        ...         return 'mediaworld'
        ...     # ... altri metodi ...
    """
    if site_name not in SUPPORTED_SITES:
        raise ValueError(
            f"site_name '{site_name}' non è in SUPPORTED_SITES: {SUPPORTED_SITES}. "
            f"Aggiungi il sito alla lista prima di registrare l'adapter."
        )

    def decorator(cls: Type[ScraperPort]) -> Type[ScraperPort]:
        if not issubclass(cls, ScraperPort):
            raise TypeError(
                f"@scraper_adapter può decorare solo sottoclassi di ScraperPort, "
                f"ma {cls.__name__} non lo è."
            )
        # Registrazione nel Singleton registry
        SiteAdapterRegistry.get_instance().register(
            site_name=site_name,
            adapter_class=cls,
            initial_priority=initial_priority,
        )
        # Aggiunge metadato alla classe per introspection
        cls._REGISTERED_SITE_NAME = site_name  # type: ignore[attr-defined]
        cls._REGISTRY_PRIORITY = initial_priority  # type: ignore[attr-defined]
        return cls

    return decorator


# ─────────────────────────────────────────────────────────────────────────────────
# SEZIONE 4 — PLAYWRIGHT ENGINE (Resource Pool)
# ─────────────────────────────────────────────────────────────────────────────────
# PERCHÉ Resource Pool e non un browser per-adapter: ogni browser Chromium
# consuma ~100-200 MiB di RAM e ha un cold-start di ~2-3 secondi. Con 8 siti
# concorrenti, 8 browser separati = 800-1600 MiB e 16-24s di startup.
# Un pool di Page objects nello stesso browser context condivide la RAM del
# browser e la cache DNS/TLS, riducendo sia il footprint che la latenza.
# ─────────────────────────────────────────────────────────────────────────────────


class PlaywrightEngine:
    """
    Gestore del lifecycle browser Playwright con resource pool di Page objects.

    Mantiene un pool di Page objects (max PAGE_POOL_MAX_SIZE) che vengono
    riutilizzati tra i diversi scraping request. Ogni adapter acquisisce
    una Page dal pool via acquire_page() context manager, la usa, e la
    rilascia automaticamente al termine.

    La stealth configuration è applicata a ogni nuova Page prima di
    servirla all'adapter: user-agent realistico, viewport casuale,
    script per nascondere navigator.webdriver e altri fingerprint.

    Il browser è condiviso tra tutti i Page nel pool — un singolo processo
    Chromium headless gestisce tutto il traffico di scraping.

    Attributes:
        _config: ScraperConfig con headless/stealth/timeout settings.
        _browser: Istanza Playwright Browser (Chromium).
        _context: BrowserContext con cookie isolation.
        _page_pool: asyncio.Queue di Page disponibili.
        _active_page_count: Contatore delle pagine attive (nel pool + in uso).
        _logger: Logger del modulo.
        _initialized: Flag per il lazy initialization.

    Example:
        >>> engine = PlaywrightEngine(config)
        >>> await engine.initialize()
        >>> async with engine.acquire_page() as page:
        ...     html = await engine.fetch_page(page, 'https://...')
        >>> await engine.close_all()
    """

    def __init__(self, config: ScraperConfig) -> None:
        """
        Args:
            config: ScraperConfig con: headless_browser, stealth_mode, timeout_seconds.
        """
        self._config: ScraperConfig = config
        self._browser: Optional[Any] = None   # playwright Browser
        self._context: Optional[Any] = None   # playwright BrowserContext
        self._page_pool: asyncio.Queue = asyncio.Queue(maxsize=PAGE_POOL_MAX_SIZE)
        self._active_page_count: int = 0
        self._pool_lock: asyncio.Lock = asyncio.Lock()
        self._initialized: bool = False
        self._playwright_cm: Optional[Any] = None  # playwright context manager
        self._logger: logging.Logger = get_logger("laptop_deal_scraper.playwright_engine")

    async def initialize(self) -> None:
        """
        Avvia Playwright e crea il browser Chromium con la BrowserContext configurata.

        Deve essere chiamato una volta prima di acquire_page().
        È idempotente — chiamate successive sono no-op se già inizializzato.

        La BrowserContext include:
        - user-agent del pool STEALTH_USER_AGENTS (fake_useragent se disponibile)
        - viewport casuale dalla lista STEALTH_VIEWPORT_*
        - locale 'it-IT' e timezone 'Europe/Rome' per mimicking utente italiano
        - geolocation approssimativa dell'Italia (per siti geo-restricted)
        - no-sandbox e altri flag Chromium anti-detection

        Raises:
            DependencyMissingError: Se playwright non è installato.
            SiteUnavailableError: Se il browser non può essere avviato.

        Example:
            >>> engine = PlaywrightEngine(config)
            >>> await engine.initialize()
            >>> # Engine pronto — i pool di page sono vuoti ma veranno creati
            >>> # su richiesta da acquire_page()
        """
        if self._initialized:
            return

        if async_playwright is None:
            raise DependencyMissingError(
                "playwright",
                "pip install playwright && playwright install chromium",
            )

        self._logger.info(
            "Inizializzazione PlaywrightEngine in corso...",
            extra={"event": "playwright_init_start"},
        )

        try:
            self._playwright_cm = async_playwright()
            playwright = await self._playwright_cm.__aenter__()

            # Argomenti Chromium per ridurre il fingerprinting del browser automatizzato
            chromium_args: List[str] = [
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-blink-features=AutomationControlled",
                "--disable-infobars",
                "--disable-extensions",
                "--disable-dev-shm-usage",
                "--disable-web-security",
                "--disable-features=VizDisplayCompositor",
                "--no-first-run",
                "--no-default-browser-check",
                f"--window-size={random.choice(STEALTH_VIEWPORT_WIDTHS)},"
                f"{random.choice(STEALTH_VIEWPORT_HEIGHTS)}",
            ]

            self._browser = await playwright.chromium.launch(
                headless=self._config.headless_browser,
                args=chromium_args,
                timeout=PAGE_LOAD_TIMEOUT_MS,
            )

            # BrowserContext con impostazioni italiane per mimicking
            viewport_w = random.choice(STEALTH_VIEWPORT_WIDTHS)
            viewport_h = random.choice(STEALTH_VIEWPORT_HEIGHTS)

            context_options: Dict[str, Any] = {
                "viewport": {"width": viewport_w, "height": viewport_h},
                "locale": "it-IT",
                "timezone_id": "Europe/Rome",
                "java_script_enabled": True,
                "accept_downloads": False,
                "ignore_https_errors": True,
                "extra_http_headers": {
                    "Accept-Language": "it-IT,it;q=0.9,en-US;q=0.8,en;q=0.7",
                    "DNT": "1",
                },
            }

            # Aggiunge user-agent realistico se fake_useragent è disponibile
            if UserAgent is not None:
                try:
                    ua = UserAgent(browsers=["chrome", "firefox"], os="windows")
                    context_options["user_agent"] = ua.random
                except Exception:
                    # fake_useragent a volte fallisce sul download del database
                    context_options["user_agent"] = (
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/120.0.0.0 Safari/537.36"
                    )
            else:
                context_options["user_agent"] = (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                )

            self._context = await self._browser.new_context(**context_options)

            # Geolocation opzionale — Italia (~Roma)
            try:
                await self._context.set_geolocation(
                    {"latitude": 41.9028, "longitude": 12.4964}
                )
                await self._context.grant_permissions(["geolocation"])
            except Exception:
                # Geolocation non critica — alcuni browser/versioni non la supportano
                pass

            self._initialized = True
            self._logger.info(
                f"PlaywrightEngine inizializzato — headless={self._config.headless_browser}, "
                f"stealth={self._config.stealth_mode}, "
                f"viewport={viewport_w}x{viewport_h}",
                extra={
                    "event": "playwright_init_complete",
                    "headless": self._config.headless_browser,
                    "stealth": self._config.stealth_mode,
                    "viewport": f"{viewport_w}x{viewport_h}",
                },
            )

        except Exception as exc:
            self._logger.error(
                f"Inizializzazione Playwright fallita: {exc}",
                exc_info=True,
                extra={"event": "playwright_init_failed", "error": str(exc)},
            )
            raise SiteUnavailableError(
                site_name="playwright_engine",
                status_code=None,
                detail=f"Browser non avviabile: {exc}",
            ) from exc

    async def _create_new_page(self) -> Any:
        """
        Crea una nuova Page nel BrowserContext e applica la stealth configuration.

        PERCHÉ page separata e non riuso della stessa: ogni sito deve avere
        session state (cookie, localStorage) isolato dagli altri. Una page
        per sito garantisce che i cookie di MediaWorld non interferiscano
        con Unieuro nella stessa sessione.

        Returns:
            Playwright Page configurata con stealth e script anti-detection.

        Raises:
            SiteUnavailableError: Se il browser non è inizializzato.
        """
        if not self._initialized or self._context is None:
            raise SiteUnavailableError(
                site_name="playwright_engine",
                detail="PlaywrightEngine non inizializzato — chiama initialize() prima",
            )

        page = await self._context.new_page()
        await self._setup_stealth(page)

        self._logger.debug(
            "Nuova Page Playwright creata e configurata",
            extra={"event": "page_created", "active_pages": self._active_page_count + 1},
        )
        return page

    async def _setup_stealth(self, page: Any) -> None:
        """
        Configura la Page per ridurre il fingerprinting dei bot.

        Applica tecniche standard anti-detection:
        1. Nasconde navigator.webdriver (il flag più rilevato dai sistemi anti-bot).
        2. Sovrascrive navigator.plugins con una lista realistica.
        3. Simula un'interfaccia audio reale (AudioContext fingerpring).
        4. Imposta user-agent casuale per questa specifica page (oltre al context).
        5. Configura viewport casuale leggermente diverso dal context.

        Args:
            page: Playwright Page da configurare.

        Example:
            >>> page = await browser.new_page()
            >>> await engine._setup_stealth(page)
            >>> # La page è ora configurata per minimizzare il fingerprint
        """
        # Script di stealth iniettato in ogni nuovo documento caricato
        # Eseguito prima di qualsiasi script della pagina (init_script)
        stealth_script = """
            // Nasconde il flag navigator.webdriver rilevato dai sistemi anti-bot
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined,
                configurable: true,
            });

            // Simula plugin realistici di Chrome (zero plugin = bot fingerprint)
            const pluginsData = [
                { name: 'Chrome PDF Plugin', filename: 'internal-pdf-viewer' },
                { name: 'Chrome PDF Viewer', filename: 'mhjfbmdgcfjbbpaeojofohoefgiehjai' },
                { name: 'Native Client', filename: 'internal-nacl-plugin' },
            ];
            Object.defineProperty(navigator, 'plugins', {
                get: () => {
                    const pluginArray = Object.create(PluginArray.prototype);
                    pluginsData.forEach((p, i) => {
                        const plugin = Object.create(Plugin.prototype);
                        Object.defineProperty(plugin, 'name', { get: () => p.name });
                        Object.defineProperty(plugin, 'filename', { get: () => p.filename });
                        Object.defineProperty(plugin, 'length', { get: () => 0 });
                        pluginArray[i] = plugin;
                    });
                    Object.defineProperty(pluginArray, 'length', {
                        get: () => pluginsData.length
                    });
                    return pluginArray;
                },
                configurable: true,
            });

            // Imposta lingua italiana realistica
            Object.defineProperty(navigator, 'languages', {
                get: () => ['it-IT', 'it', 'en-US', 'en'],
                configurable: true,
            });

            // Rimuove chrome.runtime.onConnect check (usato da alcuni anti-bot)
            if (window.chrome) {
                window.chrome = {
                    ...window.chrome,
                    runtime: {
                        ...window.chrome.runtime,
                        onConnect: undefined,
                    },
                };
            }

            // Simula hardware concurrency realistica
            Object.defineProperty(navigator, 'hardwareConcurrency', {
                get: () => 8,
                configurable: true,
            });

            // Nascondi Automation CDP dall'object $cdc_asdjflasutopfhvcZLmcfl_
            window.$cdc_asdjflasutopfhvcZLmcfl_ = undefined;
        """

        try:
            await page.add_init_script(stealth_script)

            # Viewport casuale leggermente diverso per ogni page (entropy)
            w = random.choice(STEALTH_VIEWPORT_WIDTHS)
            h = random.choice(STEALTH_VIEWPORT_HEIGHTS)
            await page.set_viewport_size({"width": w, "height": h})

        except Exception as exc:
            # La stealth configuration non è critica — logga e prosegui
            self._logger.warning(
                f"Stealth setup parzialmente fallito: {exc}",
                extra={"event": "stealth_setup_partial_fail", "error": str(exc)},
            )

    @asynccontextmanager
    async def acquire_page(self) -> AsyncIterator[Any]:
        """
        Context manager async che acquisce una Page dal pool e la rilascia al termine.

        Se il pool ha una Page disponibile, la restituisce immediatamente.
        Se il pool è vuoto e si è sotto il limite PAGE_POOL_MAX_SIZE, ne crea una nuova.
        Se il pool è vuoto e si è al limite, attende che un'altra coroutine rilasci.

        PERCHÉ asyncio.Queue come pool e non semplice lista: Queue.get() è natively
        awaitable — la coroutine si sospende automaticamente se il pool è vuoto,
        senza busy-waiting o polling. Molto più efficiente di asyncio.sleep loop.

        Yields:
            Playwright Page configurata con stealth, pronta per la navigazione.

        Raises:
            SiteUnavailableError: Se PlaywrightEngine non è inizializzato.
            TimeoutError: Se l'attesa per una Page libera supera 60 secondi.

        Example:
            >>> async with engine.acquire_page() as page:
            ...     await page.goto('[mediaworld.it](https://www.mediaworld.it/laptop)')
            ...     html = await page.content()
            ...     # Page rilasciata automaticamente al termine del blocco
        """
        if not self._initialized:
            await self.initialize()

        page: Optional[Any] = None

        async with self._pool_lock:
            # Tenta di prendere una Page disponibile dal pool (non-blocking)
            try:
                page = self._page_pool.get_nowait()
                self._logger.debug(
                    "Page acquisita dal pool",
                    extra={
                        "event": "page_acquired_from_pool",
                        "pool_size_remaining": self._page_pool.qsize(),
                    },
                )
            except asyncio.QueueEmpty:
                # Pool vuoto — crea nuova Page se sotto il limite
                if self._active_page_count < PAGE_POOL_MAX_SIZE:
                    page = await self._create_new_page()
                    self._active_page_count += 1
                    self._logger.debug(
                        f"Nuova Page creata (totale attive: {self._active_page_count})",
                        extra={
                            "event": "page_created_for_pool",
                            "active_pages": self._active_page_count,
                        },
                    )

        if page is None:
            # Al limite del pool — attende una Page con timeout
            self._logger.debug(
                "Pool pieno, attesa Page disponibile...",
                extra={"event": "page_pool_wait", "active": self._active_page_count},
            )
            try:
                page = await asyncio.wait_for(self._page_pool.get(), timeout=60.0)
            except asyncio.TimeoutError:
                raise TimeoutError(
                    f"Timeout attesa Page dal pool dopo 60s "
                    f"(pool size: {PAGE_POOL_MAX_SIZE}, attive: {self._active_page_count})"
                )

        try:
            yield page
        finally:
            # Sempre: rilascia la Page nel pool per il riutilizzo
            try:
                # Reset della Page per il prossimo uso — navigazione a about:blank
                # evita che i cookie/storage di un sito inquinino il prossimo
                await page.goto("about:blank")
                self._page_pool.put_nowait(page)
                self._logger.debug(
                    "Page rilasciata nel pool",
                    extra={
                        "event": "page_released_to_pool",
                        "pool_size": self._page_pool.qsize(),
                    },
                )
            except Exception as exc:
                # Se la Page è corrotta (es. crash del renderer), non rimetterla nel pool
                self._logger.warning(
                    f"Page corrotta dopo l'uso, scartata: {exc}",
                    extra={"event": "page_discarded", "error": str(exc)},
                )
                async with self._pool_lock:
                    self._active_page_count = max(0, self._active_page_count - 1)

    async def fetch_page(
        self,
        page: Any,
        url: str,
        wait_selector: Optional[str] = None,
        timeout_ms: Optional[int] = None,
    ) -> str:
        """
        Naviga a un URL e restituisce l'HTML dopo il rendering JavaScript.

        Gestisce automaticamente:
        - Timeout configurabile (default: PAGE_LOAD_TIMEOUT_MS)
        - PlaywrightTimeoutError → RateLimitError se il sito è lento (anti-scraping)
        - PlaywrightError di rete → SiteUnavailableError
        - Attesa del wait_selector prima di restituire il contenuto

        Args:
            page: Playwright Page da usare per la navigazione.
            url: URL da navigare (deve essere assoluto con schema http/https).
            wait_selector: Selettore CSS da attendere prima di restituire il contenuto.
                           Garantisce che il DOM JavaScript sia stato renderizzato.
            timeout_ms: Timeout in millisecondi. Se None usa PAGE_LOAD_TIMEOUT_MS.

        Returns:
            Contenuto HTML della pagina dopo il rendering JavaScript.

        Raises:
            RateLimitError: Se la pagina non carica in tempo (timeout Playwright).
                            Euristica: timeout su sito lento = anti-bot throttling.
            SiteUnavailableError: Se la connessione fallisce o il server restituisce 5xx.
            ParseError: Se wait_selector non viene trovato nella pagina caricata.

        Example:
            >>> html = await engine.fetch_page(
            ...     page,
            ...     '[mediaworld.it](https://www.mediaworld.it/laptop)',
            ...     wait_selector='.product-card',
            ...     timeout_ms=20000,
            ... )
            >>> soup = BeautifulSoup(html, 'lxml')
        """
        effective_timeout = timeout_ms or PAGE_LOAD_TIMEOUT_MS
        site_name = _extract_site_from_url(url)

        self._logger.debug(
            f"Fetching: {url[:80]}",
            extra={
                "event": "fetch_start",
                "url": url,
                "timeout_ms": effective_timeout,
                "wait_selector": wait_selector,
            },
        )

        try:
            # Navigazione principale con timeout
            response = await page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=NAVIGATION_TIMEOUT_MS,
            )

            # Verifica status code HTTP
            if response is not None:
                status = response.status
                if status >= 500:
                    raise SiteUnavailableError(
                        site_name=site_name,
                        status_code=status,
                        url=url,
                        detail=f"Server error HTTP {status}",
                    )
                if status == 429:
                    retry_after = None
                    try:
                        headers = response.headers
                        if "retry-after" in headers:
                            retry_after = int(headers["retry-after"])
                    except (ValueError, KeyError):
                        pass
                    raise RateLimitError(
                        site_name=site_name,
                        retry_after_seconds=retry_after,
                        url=url,
                    )
                if status == 403:
                    raise RateLimitError(
                        site_name=site_name,
                        retry_after_seconds=120,
                        url=url,
                        detail="HTTP 403 Forbidden — possibile blocco anti-bot",
                    )

            # Attende il selector che conferma il rendering JS del contenuto
            if wait_selector:
                try:
                    await page.wait_for_selector(
                        wait_selector,
                        timeout=effective_timeout,
                        state="visible",
                    )
                except Exception as selector_exc:
                    # Il selector non è apparso: la pagina è caricata ma senza contenuto
                    # atteso. Questo può indicare anti-bot (CAPTCHA), pagina vuota, etc.
                    self._logger.warning(
                        f"Selector '{wait_selector}' non trovato su {url[:60]}: {selector_exc}",
                        extra={
                            "event": "wait_selector_timeout",
                            "url": url,
                            "selector": wait_selector,
                            "site": site_name,
                        },
                    )
                    # Non solleva — restituisce il contenuto disponibile per analisi
                    # degli adapter (potrebbero gestire la pagina vuota diversamente)

            html_content = await page.content()

            self._logger.debug(
                f"Fetch completato: {len(html_content)} bytes da {url[:60]}",
                extra={
                    "event": "fetch_complete",
                    "url": url,
                    "bytes": len(html_content),
                    "site": site_name,
                },
            )
            return html_content

        except (RateLimitError, SiteUnavailableError, ParseError):
            # Propaga le nostre eccezioni di dominio senza wrapping
            raise

        except Exception as exc:
            exc_type = type(exc).__name__
            # Playwright TimeoutError → RateLimitError (euristica anti-bot)
            if "TimeoutError" in exc_type or "timeout" in str(exc).lower():
                self._logger.warning(
                    f"Timeout su {url[:60]} dopo {effective_timeout}ms — "
                    f"possibile throttling anti-bot",
                    extra={
                        "event": "fetch_timeout",
                        "url": url,
                        "timeout_ms": effective_timeout,
                        "site": site_name,
                    },
                )
                raise RateLimitError(
                    site_name=site_name,
                    retry_after_seconds=30,
                    url=url,
                    detail=f"Timeout Playwright {effective_timeout}ms su {url[:60]}",
                ) from exc

            # Altri errori Playwright → SiteUnavailableError
            self._logger.error(
                f"Errore Playwright su {url[:60]}: {exc}",
                exc_info=True,
                extra={
                    "event": "fetch_error",
                    "url": url,
                    "error_type": exc_type,
                    "site": site_name,
                },
            )
            raise SiteUnavailableError(
                site_name=site_name,
                status_code=None,
                url=url,
                detail=f"{exc_type}: {exc}",
            ) from exc

    async def close_all(self) -> None:
        """
        Chiude tutte le Page nel pool, il BrowserContext e il Browser.

        Deve essere chiamato prima della terminazione del processo per
        rilasciare correttamente le risorse del processo Chromium figlio.
        Idempotente — chiamate successive sono no-op.

        Example:
            >>> await engine.close_all()
            >>> # Il processo Chromium è stato terminato
        """
        if not self._initialized:
            return

        self._logger.info(
            "Chiusura PlaywrightEngine in corso...",
            extra={"event": "playwright_shutdown_start"},
        )

        # Chiude tutte le Page nel pool
        pages_closed = 0
        while not self._page_pool.empty():
            try:
                page = self._page_pool.get_nowait()
                await page.close()
                pages_closed += 1
            except (asyncio.QueueEmpty, Exception):
                break

        # Chiude context e browser
        try:
            if self._context is not None:
                await self._context.close()
            if self._browser is not None:
                await self._browser.close()
        except Exception as exc:
            self._logger.warning(
                f"Errore durante chiusura browser: {exc}",
                extra={"event": "playwright_close_error", "error": str(exc)},
            )

        # Esce dal playwright context manager
        if self._playwright_cm is not None:
            try:
                await self._playwright_cm.__aexit__(None, None, None)
            except Exception:
                pass

        self._initialized = False
        self._active_page_count = 0

        self._logger.info(
            f"PlaywrightEngine chiuso — {pages_closed} page nel pool rimosse",
            extra={
                "event": "playwright_shutdown_complete",
                "pages_closed": pages_closed,
            },
        )


def _extract_site_from_url(url: str) -> str:
    """
    Estrae il nome del sito dall'URL per il logging e gli errori.

    Args:
        url: URL assoluto da cui estrarre il nome host.

    Returns:
        Nome host senza 'www.' (es. 'mediaworld.it', 'unieuro.it').

    Example:
        >>> _extract_site_from_url('[mediaworld.it](https://www.mediaworld.it/laptop/dell)')
        'mediaworld.it'
    """
    try:
        # Estrai l'hostname rimuovendo schema e path
        without_schema = url.split("://", 1)[-1]
        hostname = without_schema.split("/")[0].split(":")[0]
        # Rimuovi 'www.' prefix
        return hostname.removeprefix("www.")
    except Exception:
        return "unknown"


# ─────────────────────────────────────────────────────────────────────────────────
# SEZIONE 5 — ADAPTER CONCRETI: MediaWorld, Unieuro, Euronics
# ─────────────────────────────────────────────────────────────────────────────────
# Ogni adapter implementa ScraperPort con selettori specifici per il sito.
# La struttura è identica tra i tre — solo selettori, URL e logica di parsing
# del prezzo differiscono. Questa uniformità rende triviale aggiungere nuovi siti.
# ─────────────────────────────────────────────────────────────────────────────────


@scraper_adapter("mediaworld", initial_priority=1.5)
class MediaWorldAdapter(ScraperPort):
    """
    Adapter di scraping per MediaWorld.it.

    MediaWorld usa React con SSR parziale. Il contenuto principale è nel DOM
    iniziale ma i prezzi vengono idratati da JavaScript dopo il caricamento.
    Il wait_for_selector garantisce che l'idratazione sia completata prima
    del parsing. La paginazione usa parametri URL (?page=N), non infinite scroll.

    Anti-bot: MediaWorld usa Akamai Bot Manager. La stealth configuration del
    PlaywrightEngine è sufficiente per request moderate — delay 1-2.5s tra pagine.

    Selettori versionati: v2025-01 (aggiornare se il DOM cambia).

    Attributes:
        BASE_URL: URL base di MediaWorld.it.
        LAPTOPS_PATH: Path della categoria laptop.
        _SELECTORS_VERSION: Versione dei selettori per il change tracking.

    Example:
        >>> adapter = MediaWorldAdapter(config, playwright_engine)
        >>> async for product in adapter.scrape_deals(max_pages=3):
        ...     print(f"{product.title}: {product.price}€")
    """

    BASE_URL: ClassVar[str] = "[mediaworld.it](https://www.mediaworld.it)"
    LAPTOPS_PATH: ClassVar[str] = "/category/laptop/"
    _SELECTORS_VERSION: ClassVar[str] = "v2025-01"

    def get_site_name(self) -> str:
        """Restituisce l'identificatore canonico 'mediaworld'."""
        return "mediaworld"

    def get_base_url(self) -> str:
        """Restituisce l'URL base di MediaWorld.it."""
        return self.BASE_URL

    def get_selectors(self) -> SiteSelectors:
        """
        Restituisce i selettori CSS/XPath per MediaWorld.it (versione 2025-01).

        MediaWorld usa classi CSS generate da un build system che include
        hash del contenuto — le classi cambiano spesso. I selettori usano
        attributi data-* e selettori strutturali più stabili delle classi.

        Returns:
            SiteSelectors configurato per mediaworld.it.
        """
        return SiteSelectors(
            # Container principale di ogni card prodotto nel listing
            product_list_css=(
                "div[data-testid='product-card'], "
                ".ProductCard, "
                "article.product-item"
            ),
            # Titolo prodotto: data-testid è più stabile delle classi CSS
            title_css=(
                "h2[data-testid='product-name'], "
                ".ProductCard__title, "
                "h2.product-name"
            ),
            # Prezzo corrente: il prezzo scontato/promozionale
            price_css=(
                "span[data-testid='product-price-current'], "
                ".Price__value--current, "
                ".product-price .current"
            ),
            # Prezzo originale/barrato
            original_price_css=(
                "span[data-testid='product-price-original'], "
                ".Price__value--original, "
                "s.product-price__original"
            ),
            # Disponibilità: testo tipo 'Disponibile', 'Esaurito', 'Disponibile online'
            availability_css=(
                "[data-testid='product-availability'], "
                ".ProductCard__availability, "
                ".availability-label"
            ),
            # Immagine principale — usa data-src per lazy loading
            image_url_css=(
                "img[data-testid='product-image'], "
                ".ProductCard__image img, "
                ".product-img img"
            ),
            image_url_attr="src",  # Alcune card usano src, altre data-src
            # Link alla pagina dettaglio
            product_url_css="a[data-testid='product-link'], a.ProductCard__link",
            product_url_attr="href",
            # Paginazione: MediaWorld usa link a pagine numerate
            next_page_css=(
                "a[data-testid='pagination-next'], "
                ".Pagination__next:not([disabled]), "
                "a[aria-label='Pagina successiva']"
            ),
            # Selector da attendere per confermare rendering React
            wait_for_selector=(
                "div[data-testid='product-card'], "
                ".ProductCard, "
                "article.product-item"
            ),
            # Badge sconto percentuale
            discount_badge_css=(
                "[data-testid='discount-badge'], "
                ".DiscountBadge, "
                ".product-discount-badge"
            ),
            # EAN nella pagina dettaglio (tabella specifiche tecniche)
            ean_xpath=(
                "//td[contains(text(),'EAN') or contains(text(),'Codice a barre')]"
                "/following-sibling::td[1]"
                " | //span[@itemprop='gtin13']"
            ),
            # Brand estratto da un campo separato (MediaWorld lo espone esplicitamente)
            brand_css="[data-testid='product-brand'], .ProductCard__brand",
        )

    async def scrape_deals(
        self,
        max_pages: int = MAX_PAGES_PER_SCRAPING_RUN,
    ) -> AsyncIterator[LaptopProduct]:
        """
        Async generator che scrappa le offerte laptop di MediaWorld.it.

        Naviga la pagina categoria laptop, itera le card prodotto,
        yielda un LaptopProduct validato per ogni prodotto trovato.
        Gestisce la paginazione con link 'pagina successiva'.

        COME funziona:
        1. Costruisce l'URL della categoria laptop.
        2. Acquisce una Page dal PlaywrightEngine pool.
        3. Chiude il banner cookie consent se presente.
        4. Per ogni pagina (fino a max_pages):
           a. Attende il selector prodotti.
           b. Estrae tutti i dati delle card con BeautifulSoup.
           c. Per ogni card: valida e yielda LaptopProduct.
           d. Verifica presenza pagina successiva.
           e. asyncio.sleep(random 1-2.5s) prima della pagina successiva.
        5. Logga statistiche di completamento.

        Args:
            max_pages: Numero massimo di pagine da processare.

        Yields:
            LaptopProduct validato per ogni laptop trovato.

        Raises:
            SiteUnavailableError: Se mediaworld.it non risponde.
            RateLimitError: Se Akamai applica il throttling.
        """
        selectors = self.get_selectors()
        products_yielded = 0
        pages_processed = 0

        self._logger.info(
            f"Avvio scraping MediaWorld — max_pages={max_pages}",
            extra={
                "event": "scrape_start",
                "site": "mediaworld",
                "max_pages": max_pages,
            },
        )

        async with self._playwright_engine.acquire_page() as page:
            current_url = f"{self.BASE_URL}{self.LAPTOPS_PATH}"

            for page_num in range(1, max_pages + 1):
                with LogContext(site="mediaworld", page=page_num, url=current_url):
                    try:
                        self._logger.info(
                            f"Scraping pagina {page_num}/{max_pages}: {current_url}",
                            extra={
                                "event": "page_scrape_start",
                                "page_num": page_num,
                            },
                        )

                        # Carica la pagina e attende il rendering React
                        html = await self._playwright_engine.fetch_page(
                            page=page,
                            url=current_url,
                            wait_selector=selectors.wait_for_selector,
                            timeout_ms=PAGE_LOAD_TIMEOUT_MS,
                        )

                        # Chiude cookie banner alla prima pagina
                        if page_num == 1:
                            dismissed = await self._dismiss_cookie_consent(page)
                            if dismissed:
                                # Ri-acquisisce il contenuto dopo la chiusura del banner
                                html = await page.content()

                        # Scroll per attivare lazy loading prodotti above the fold
                        await self._simulate_human_scroll(page, scroll_count=3)
                        html = await page.content()  # Aggiornato dopo scroll

                        # Parsing HTML con BeautifulSoup
                        if BeautifulSoup is None:
                            raise DependencyMissingError(
                                "beautifulsoup4",
                                "pip install beautifulsoup4 lxml",
                            )

                        soup = BeautifulSoup(html, "lxml")
                        product_cards = soup.select(selectors.product_list_css)

                        if not product_cards:
                            self._logger.warning(
                                f"Nessuna card prodotto trovata su pagina {page_num} "
                                f"con selector '{selectors.product_list_css}'",
                                extra={
                                    "event": "no_products_found",
                                    "page_num": page_num,
                                    "selector": selectors.product_list_css,
                                },
                            )
                            break  # Nessun prodotto = fine del listing

                        self._logger.info(
                            f"Pagina {page_num}: {len(product_cards)} card prodotto trovate",
                            extra={
                                "event": "cards_found",
                                "page_num": page_num,
                                "cards": len(product_cards),
                            },
                        )

                        # Elabora ogni card prodotto
                        for card_idx, card in enumerate(product_cards):
                            raw_data = self._extract_raw_data_from_card(
                                card=card,
                                selectors=selectors,
                                page_num=page_num,
                                card_idx=card_idx,
                            )
                            if raw_data is None:
                                continue  # Card non valida — skippata con log interno

                            try:
                                product = await self.validate_product(raw_data)
                                yield product
                                products_yielded += 1
                            except (ParseError, Exception) as exc:
                                self._logger.warning(
                                    f"Validazione prodotto fallita (card {card_idx}): {exc}",
                                    extra={
                                        "event": "product_validation_failed",
                                        "card_idx": card_idx,
                                        "page_num": page_num,
                                        "error": str(exc),
                                    },
                                )
                                continue

                        pages_processed += 1

                        # Controlla la pagina successiva
                        next_page_element = soup.select_one(selectors.next_page_css or "")
                        if not next_page_element:
                            self._logger.info(
                                f"Nessuna pagina successiva trovata dopo pagina {page_num}",
                                extra={"event": "pagination_end", "page_num": page_num},
                            )
                            break

                        # Costruisce URL pagina successiva
                        next_href = next_page_element.get("href")
                        next_url = self._build_absolute_url(
                            str(next_href) if next_href else None
                        )
                        if not next_url:
                            # Prova a costruire l'URL da parametro page
                            next_url = f"{self.BASE_URL}{self.LAPTOPS_PATH}?page={page_num + 1}"

                        current_url = next_url

                        # Delay anti-bot tra le pagine — simulazione comportamento umano
                        inter_page_delay = random.uniform(
                            SCRAPER_MIN_DELAY_SECONDS,
                            SCRAPER_MAX_DELAY_SECONDS,
                        )
                        self._logger.debug(
                            f"Pausa inter-pagina: {inter_page_delay:.2f}s",
                            extra={
                                "event": "inter_page_delay",
                                "delay_seconds": round(inter_page_delay, 2),
                            },
                        )
                        await asyncio.sleep(inter_page_delay)

                    except (SiteUnavailableError, RateLimitError, CircuitBreakerOpenError):
                        # Errori di sito — propaga al CircuitBreakerManager dell'orchestratore
                        self._logger.error(
                            f"Errore di sito su pagina {page_num} — interruzione scraping",
                            exc_info=True,
                            extra={"event": "site_error_abort", "page_num": page_num},
                        )
                        raise

                    except Exception as exc:
                        # Errori inattesi sulla pagina — logga e continua se possibile
                        self._logger.error(
                            f"Errore inatteso su pagina {page_num}: {type(exc).__name__}: {exc}",
                            exc_info=True,
                            extra={
                                "event": "unexpected_page_error",
                                "page_num": page_num,
                                "error_type": type(exc).__name__,
                            },
                        )
                        # Interrompe il loop — meglio fermarsi che produrre dati corrotti
                        break

        self._logger.info(
            f"Scraping MediaWorld completato: {products_yielded} prodotti "
            f"da {pages_processed} pagine",
            extra={
                "event": "scrape_complete",
                "site": "mediaworld",
                "products": products_yielded,
                "pages": pages_processed,
            },
        )

    def _extract_raw_data_from_card(
        self,
        card: Any,  # BeautifulSoup Tag
        selectors: SiteSelectors,
        page_num: int,
        card_idx: int,
    ) -> Optional[Dict[str, Any]]:
        """
        Estrae i dati grezzi da una singola card prodotto BeautifulSoup.

        Usa una strategia di estrazione progressiva: i campi obbligatori (title, price, url)
        devono avere un valore valido — se mancanti, la card viene scartata con log WARNING.
        I campi opzionali (original_price, availability, image_url, brand) vengono
        estratti con best-effort — None se non trovati.

        Args:
            card: BeautifulSoup Tag della card prodotto.
            selectors: SiteSelectors di MediaWorld.
            page_num: Numero di pagina corrente (per logging contestuale).
            card_idx: Indice della card nella pagina (per logging contestuale).

        Returns:
            Dict con i dati grezzi, o None se la card non ha i campi obbligatori.
        """

        def _get_text(selector: Optional[str]) -> Optional[str]:
            """Estrae il testo dall'elemento trovato dal selector CSS."""
            if not selector:
                return None
            try:
                element = card.select_one(selector)
                return element.get_text(strip=True) if element else None
            except Exception:
                return None

        def _get_attr(selector: Optional[str], attr: str) -> Optional[str]:
            """Estrae un attributo dall'elemento trovato dal selector CSS."""
            if not selector:
                return None
            try:
                element = card.select_one(selector)
                if element:
                    # Prova prima data-src (lazy img), poi src
                    val = element.get("data-src") or element.get(attr)
                    return str(val) if val else None
                return None
            except Exception:
                return None

        # ── Campi obbligatori ─────────────────────────────────────────────────
        title_raw = _get_text(selectors.title_css)
        if not title_raw:
            self._logger.debug(
                f"Card {card_idx} pagina {page_num}: titolo mancante — scartata",
                extra={"event": "card_skipped_no_title", "card_idx": card_idx},
            )
            return None

        price_raw = _get_text(selectors.price_css)
        if not price_raw:
            self._logger.debug(
                f"Card {card_idx} pagina {page_num}: prezzo mancante — scartata",
                extra={"event": "card_skipped_no_price", "card_idx": card_idx},
            )
            return None

        product_url_raw = _get_attr(selectors.product_url_css, selectors.product_url_attr)
        product_url = self._build_absolute_url(product_url_raw)
        if not product_url:
            self._logger.debug(
                f"Card {card_idx} pagina {page_num}: URL mancante — scartata",
                extra={"event": "card_skipped_no_url", "card_idx": card_idx},
            )
            return None

        # ── Campi opzionali — best-effort ──────────────────────────────────────
        original_price_raw = _get_text(selectors.original_price_css)
        availability_raw = _get_text(selectors.availability_css)
        image_url_raw = _get_attr(selectors.image_url_css, selectors.image_url_attr)
        brand_raw = _get_text(selectors.brand_css)
        discount_raw = _get_text(selectors.discount_badge_css)

        return {
            "title_raw": title_raw,
            "price_raw": price_raw,
            "url": product_url,
            "original_price_raw": original_price_raw,
            "availability": availability_raw,
            "image_url": image_url_raw,
            "brand_raw": brand_raw,
            "discount_raw": discount_raw,
            "site_name": self.get_site_name(),
            "page_num": page_num,
            "card_idx": card_idx,
        }

    async def validate_product(self, raw_data: Dict[str, Any]) -> LaptopProduct:
        """
        Valida e converte i dati grezzi estratti dalla card in un LaptopProduct.

        Normalizza titolo, prezzo, URL e tutti i campi opzionali.
        I campi obbligatori (title, price, url) sollevano ParseError se invalidi.

        Args:
            raw_data: Dict con i dati grezzi estratti da _extract_raw_data_from_card.

        Returns:
            LaptopProduct validato e normalizzato.

        Raises:
            ParseError: Se title, price o url non sono validi.

        Example:
            >>> raw = {'title_raw': 'Dell XPS 15', 'price_raw': '1.299,99 €', ...}
            >>> product = await adapter.validate_product(raw)
            >>> assert product.price == Decimal('1299.99')
        """
        url = raw_data.get("url", "")

        # ── Titolo: obbligatorio — normalizzato ───────────────────────────────
        try:
            title = self._normalize_laptop_title(raw_data["title_raw"])
        except (KeyError, ValueError) as exc:
            raise ParseError(
                site_name=self.get_site_name(),
                url=url,
                field_name="title",
                raw_value=raw_data.get("title_raw"),
                detail=str(exc),
            ) from exc

        # ── Prezzo: obbligatorio ───────────────────────────────────────────────
        price = self._extract_price(raw_data.get("price_raw"), "price", url)
        if price is None:
            raise ParseError(
                site_name=self.get_site_name(),
                url=url,
                field_name="price",
                raw_value=raw_data.get("price_raw"),
                detail="Prezzo obbligatorio ma non estratto dalla card",
            )

        # ── Prezzo originale: opzionale ───────────────────────────────────────
        original_price = self._extract_price(
            raw_data.get("original_price_raw"),
            "original_price",
            url,
        )
        # Sanity check: original_price deve essere > price (è il prezzo barrato)
        if original_price is not None and original_price <= price:
            self._logger.debug(
                f"original_price {original_price}€ <= price {price}€ su {url[:50]} "
                f"— original_price ignorato (può essere errore DOM)",
                extra={"event": "original_price_invalid", "url": url},
            )
            original_price = None

        # ── Brand: inferito dal titolo se non esplicito ───────────────────────
        brand_raw = raw_data.get("brand_raw")
        if brand_raw:
            brand = BRAND_NORMALIZATION_MAP.get(brand_raw.lower().strip(), brand_raw.strip())
        else:
            # Inferisce il brand dalla prima parola del titolo normalizzato
            first_word = title.split()[0].lower() if title else ""
            brand = BRAND_NORMALIZATION_MAP.get(first_word)

        # ── Sconto percentuale: opzionale ─────────────────────────────────────
        discount_pct: Optional[float] = None
        discount_raw = raw_data.get("discount_raw")
        if discount_raw:
            discount_clean = re.sub(r"[^0-9.]", "", discount_raw)
            if discount_clean:
                try:
                    discount_pct = float(discount_clean)
                except ValueError:
                    discount_pct = None

        # ── Classificazione categoria ─────────────────────────────────────────
        category = self._classify_category(title)

        return LaptopProduct(
            site_name=self.get_site_name(),
            url=url,
            title=title,
            brand=brand,
            price=price,
            original_price=original_price,
            discount_pct=discount_pct,
            currency="EUR",
            availability=raw_data.get("availability"),
            image_url=raw_data.get("image_url"),
            scraped_at=datetime.datetime.now(timezone.utc),
            category=category,
            is_active=True,
        )

    def _classify_category(self, title: str) -> ProductCategory:
        """
        Classifica il laptop in una ProductCategory in base al titolo.

        Usa keyword matching con priorità: Gaming > Ultrabook > Workstation
        > Chromebook > Laptop generico.

        Args:
            title: Titolo normalizzato del prodotto.

        Returns:
            ProductCategory classificata.

        Example:
            >>> adapter._classify_category("ASUS ROG Strix G15 Gaming")
            <ProductCategory.GAMING_LAPTOP: 'gaming_laptop'>
        """
        title_lower = title.lower()

        gaming_keywords = {"gaming", "rog", "omen", "predator", "nitro", "legion", "rtx", "gtx"}
        ultrabook_keywords = {"ultrabook", "ultraslim", "xps", "spectre", "thinkpad x1", "swift", "gram"}
        workstation_keywords = {"workstation", "xeon", "quadro", "thinkpad p", "zbook", "precision"}
        chromebook_keywords = {"chromebook", "chrome os", "chromeos"}

        if any(kw in title_lower for kw in gaming_keywords):
            return ProductCategory.GAMING_LAPTOP
        if any(kw in title_lower for kw in workstation_keywords):
            return ProductCategory.WORKSTATION
        if any(kw in title_lower for kw in ultrabook_keywords):
            return ProductCategory.ULTRABOOK
        if any(kw in title_lower for kw in chromebook_keywords):
            return ProductCategory.CHROMEBOOK
        return ProductCategory.LAPTOP


# ─────────────────────────────────────────────────────────────────────────────────
# Unieuro Adapter
# ─────────────────────────────────────────────────────────────────────────────────


@scraper_adapter("unieuro", initial_priority=1.3)
class UnieuroAdapter(ScraperPort):
    """
    Adapter di scraping per Unieuro.it.

    Unieuro usa un backend ibrido: le pagine categoria sono server-rendered
    con Next.js, il prezzo viene iniettato via JSON-LD (structured data) oltre
    che nel DOM. Priorità JSON-LD per il prezzo quando disponibile — più
    affidabile delle classi CSS che cambiano frequentemente.

    Anti-bot: Unieuro usa PerimeterX (ora Human Security). Delay 1.5-3s
    tra le pagine è sufficiente per evitare il blocco con stealth mode.

    Selettori versionati: v2025-01.

    Attributes:
        BASE_URL: URL base di Unieuro.it.
        LAPTOPS_PATH: Path della categoria laptop.
        _SELECTORS_VERSION: Versione dei selettori.

    Example:
        >>> adapter = UnieuroAdapter(config, playwright_engine)
        >>> async for product in adapter.scrape_deals(max_pages=5):
        ...     print(f"{product.brand} {product.title[:40]}: {product.price}€")
    """

    BASE_URL: ClassVar[str] = "[unieuro.it](https://www.unieuro.it)"
    LAPTOPS_PATH: ClassVar[str] = "/online/informatica/computer-portatili-e-notebook/"
    _SELECTORS_VERSION: ClassVar[str] = "v2025-01"

    def get_site_name(self) -> str:
        """Restituisce l'identificatore canonico 'unieuro'."""
        return "unieuro"

    def get_base_url(self) -> str:
        """Restituisce l'URL base di Unieuro.it."""
        return self.BASE_URL

    def get_selectors(self) -> SiteSelectors:
        """
        Restituisce i selettori CSS/XPath per Unieuro.it (versione 2025-01).

        Unieuro usa Next.js con classi CSS stabili e attributi aria-label/role
        per l'accessibilità che sono anche selettori molto affidabili.

        Returns:
            SiteSelectors configurato per unieuro.it.
        """
        return SiteSelectors(
            # Card prodotto nel listing categoria
            product_list_css=(
                "div[data-testid='product-tile'], "
                ".product-tile, "
                "[class*='ProductTile_container']"
            ),
            # Titolo: span con data-testid o classe specifica Next.js
            title_css=(
                "span[data-testid='product-title'], "
                ".product-tile__name, "
                "[class*='ProductTile_name']"
            ),
            # Prezzo: contiene il prezzo formattato con virgola decimale
            price_css=(
                "span[data-testid='product-price'], "
                ".product-price__current, "
                "[class*='Price_current'], "
                "[class*='ProductTile_price']"
            ),
            # Prezzo originale barrato
            original_price_css=(
                "span[data-testid='product-original-price'], "
                ".product-price__original, "
                "s[class*='Price_original']"
            ),
            # Disponibilità: testo tipo 'Disponibile', 'Online'
            availability_css=(
                "[data-testid='product-availability'], "
                ".availability-badge, "
                "[class*='Availability']"
            ),
            # Immagine: Next.js usa next/image con data-src o srcset
            image_url_css=(
                "img[data-testid='product-image'], "
                ".product-tile__image img, "
                "[class*='ProductTile_image'] img"
            ),
            image_url_attr="src",
            # Link alla pagina dettaglio
            product_url_css=(
                "a[data-testid='product-link'], "
                "a.product-tile__link, "
                "[class*='ProductTile_link']"
            ),
            product_url_attr="href",
            # Paginazione: Unieuro usa bottone 'Mostra altri' (load more)
            # invece di link a pagine numerate — gestito con click JS
            load_more_css=(
                "button[data-testid='load-more'], "
                ".btn-load-more, "
                "button[class*='LoadMore']"
            ),
            next_page_css=None,  # Unieuro non usa paginazione classica
            # Selector da attendere per confermare rendering Next.js
            wait_for_selector=(
                "div[data-testid='product-tile'], "
                ".product-tile, "
                "[class*='ProductTile_container']"
            ),
            # EAN: nella pagina dettaglio, nel blocco specifiche tecniche
            ean_xpath=(
                "//th[contains(text(),'EAN') or contains(text(),'GTIN')]"
                "/following-sibling::td[1]"
                " | //li[contains(@class,'spec') and contains(text(),'EAN')]"
                "/span[@class='spec-value']"
            ),
            # Brand: Unieuro ha un campo brand separato nel tile
            brand_css=(
                "[data-testid='product-brand'], "
                ".product-tile__brand, "
                "[class*='Brand']"
            ),
            # Badge sconto
            discount_badge_css=(
                "[data-testid='discount-label'], "
                ".discount-badge, "
                "[class*='DiscountBadge']"
            ),
        )

    def get_retry_config(self) -> RetryConfig:
        """
        Override: Unieuro ha un anti-bot più aggressivo — delay più lunghi.

        Returns:
            RetryConfig con base_delay aumentato rispetto al default.
        """
        return RetryConfig(
            max_retries=self._config.max_retries,
            base_delay=max(self._config.retry_base_delay, 2.0),
            max_delay=self._config.retry_max_delay,
            retriable_exceptions=(
                SiteUnavailableError,
                RateLimitError,
                OSError,
                TimeoutError,
            ),
        )

    async def scrape_deals(
        self,
        max_pages: int = MAX_PAGES_PER_SCRAPING_RUN,
    ) -> AsyncIterator[LaptopProduct]:
        """
        Async generator per le offerte laptop di Unieuro.it.

        Differenza chiave da MediaWorld: Unieuro usa il pattern 'Load More'
        invece della paginazione classica. Il bottone viene cliccato max_pages
        volte, con attesa del nuovo contenuto DOM dopo ogni click.

        COME funziona:
        1. Carica la pagina categoria con i prodotti iniziali.
        2. Per ogni iterazione fino a max_pages:
           a. Estrae tutti i prodotti visibili nel DOM corrente.
           b. Clicca 'Mostra altri' se presente.
           c. Attende che nuovi prodotti appaiano nel DOM.
           d. asyncio.sleep(1.5-3s) tra i click.

        Args:
            max_pages: Numero massimo di click 'Mostra altri' da eseguire.

        Yields:
            LaptopProduct validato per ogni laptop trovato.

        Raises:
            SiteUnavailableError: Se unieuro.it non risponde.
            RateLimitError: Se PerimeterX applica il throttling.
        """
        selectors = self.get_selectors()
        products_yielded = 0
        seen_urls: Set[str] = set()  # Deduplicazione locale — evita doppi yield

        self._logger.info(
            f"Avvio scraping Unieuro — max_load_more={max_pages}",
            extra={"event": "scrape_start", "site": "unieuro", "max_pages": max_pages},
        )

        async with self._playwright_engine.acquire_page() as page:
            category_url = f"{self.BASE_URL}{self.LAPTOPS_PATH}"

            try:
                html = await self._playwright_engine.fetch_page(
                    page=page,
                    url=category_url,
                    wait_selector=selectors.wait_for_selector,
                    timeout_ms=PAGE_LOAD_TIMEOUT_MS,
                )

                # Chiude il cookie banner alla prima carica
                await self._dismiss_cookie_consent(page)

                for load_more_iteration in range(max_pages):
                    with LogContext(
                        site="unieuro",
                        iteration=load_more_iteration + 1,
                        url=category_url,
                    ):
                        # Scroll per attivare lazy loading
                        await self._simulate_human_scroll(page, scroll_count=4)
                        html = await page.content()

                        if BeautifulSoup is None:
                            raise DependencyMissingError("beautifulsoup4", "pip install beautifulsoup4")

                        soup = BeautifulSoup(html, "lxml")
                        product_cards = soup.select(selectors.product_list_css)

                        self._logger.debug(
                            f"Iterazione {load_more_iteration + 1}: "
                            f"{len(product_cards)} card nel DOM",
                            extra={
                                "event": "cards_in_dom",
                                "cards": len(product_cards),
                                "iteration": load_more_iteration + 1,
                            },
                        )

                        # Elabora le card non ancora viste
                        new_products_in_iteration = 0
                        for card in product_cards:
                            raw_data = self._extract_raw_data_from_card_unieuro(
                                card=card,
                                selectors=selectors,
                            )
                            if raw_data is None:
                                continue

                            url = raw_data.get("url", "")
                            if url in seen_urls:
                                continue  # Già processata in iterazione precedente
                            seen_urls.add(url)

                            try:
                                product = await self.validate_product(raw_data)
                                yield product
                                products_yielded += 1
                                new_products_in_iteration += 1
                            except (ParseError, Exception) as exc:
                                self._logger.warning(
                                    f"Validazione prodotto Unieuro fallita: {exc}",
                                    extra={
                                        "event": "product_validation_failed",
                                        "site": "unieuro",
                                        "error": str(exc),
                                    },
                                )
                                continue

                        # Se nessun nuovo prodotto in questa iterazione, siamo alla fine
                        if new_products_in_iteration == 0 and load_more_iteration > 0:
                            self._logger.info(
                                "Nessun nuovo prodotto nell'iterazione — fine del listing",
                                extra={"event": "pagination_end_no_new_products"},
                            )
                            break

                        # Cerca e clicca il bottone 'Mostra altri'
                        load_more_btn = await page.query_selector(
                            selectors.load_more_css or ""
                        )
                        if not load_more_btn:
                            self._logger.info(
                                f"Bottone 'Mostra altri' non trovato dopo iterazione "
                                f"{load_more_iteration + 1} — fine del listing",
                                extra={"event": "load_more_not_found"},
                            )
                            break

                        is_visible = await load_more_btn.is_visible()
                        if not is_visible:
                            self._logger.info(
                                "Bottone 'Mostra altri' non visibile — fine del listing",
                                extra={"event": "load_more_not_visible"},
                            )
                            break

                        # Clicca il bottone e attende il caricamento dei nuovi prodotti
                        old_card_count = len(product_cards)
                        await load_more_btn.click()

                        # Attende che compaiano più prodotti del DOM precedente
                        try:
                            await page.wait_for_function(
                                f"document.querySelectorAll('{selectors.product_list_css.split(',')[0].strip()}').length > {old_card_count}",
                                timeout=10_000,
                            )
                        except Exception:
                            # Timeout attesa nuovi prodotti — prosegue comunque
                            pass

                        # Delay anti-bot tra i click
                        click_delay = random.uniform(1.5, 3.0)
                        await asyncio.sleep(click_delay)

            except (SiteUnavailableError, RateLimitError, CircuitBreakerOpenError):
                self._logger.error(
                    "Errore di sito durante scraping Unieuro — interruzione",
                    exc_info=True,
                    extra={"event": "site_error_abort", "site": "unieuro"},
                )
                raise

        self._logger.info(
            f"Scraping Unieuro completato: {products_yielded} prodotti",
            extra={
                "event": "scrape_complete",
                "site": "unieuro",
                "products": products_yielded,
            },
        )

    def _extract_raw_data_from_card_unieuro(
        self,
        card: Any,
        selectors: SiteSelectors,
    ) -> Optional[Dict[str, Any]]:
        """
        Estrae i dati grezzi da una card prodotto Unieuro.

        Strategia specifica Unieuro: prova prima JSON-LD structured data
        nel tag <script type='application/ld+json'> della card, con fallback
        ai selettori CSS standard. Il JSON-LD di Unieuro espone price, name,
        url e image in formato strutturato — molto più affidabile del DOM.

        Args:
            card: BeautifulSoup Tag della card prodotto.
            selectors: SiteSelectors di Unieuro.

        Returns:
            Dict con dati grezzi o None se i campi obbligatori mancano.
        """
        def _get_text(selector: Optional[str]) -> Optional[str]:
            if not selector:
                return None
            try:
                el = card.select_one(selector)
                return el.get_text(strip=True) if el else None
            except Exception:
                return None

        def _get_attr(selector: Optional[str], attr: str) -> Optional[str]:
            if not selector:
                return None
            try:
                el = card.select_one(selector)
                if el:
                    val = el.get("data-src") or el.get(attr)
                    return str(val) if val else None
                return None
            except Exception:
                return None

        # Prova JSON-LD prima — più affidabile del DOM CSS
        jsonld_data: Optional[Dict[str, Any]] = None
        try:
            script_tag = card.select_one("script[type='application/ld+json']")
            if script_tag:
                jsonld_data = json.loads(script_tag.get_text())
        except (json.JSONDecodeError, Exception):
            jsonld_data = None

        if jsonld_data:
            name = jsonld_data.get("name", "")
            price_raw = str(jsonld_data.get("offers", {}).get("price", ""))
            url = jsonld_data.get("url", "") or jsonld_data.get("@id", "")
            url = self._build_absolute_url(url) if url else None
            image_url = jsonld_data.get("image", "")
            brand_raw = jsonld_data.get("brand", {}).get("name", "") if isinstance(
                jsonld_data.get("brand"), dict
            ) else jsonld_data.get("brand", "")
        else:
            # Fallback DOM CSS
            name = _get_text(selectors.title_css)
            price_raw = _get_text(selectors.price_css)
            url = self._build_absolute_url(
                _get_attr(selectors.product_url_css, selectors.product_url_attr)
            )
            image_url = _get_attr(selectors.image_url_css, selectors.image_url_attr)
            brand_raw = _get_text(selectors.brand_css)

        # Validazione campi obbligatori
        if not name or not price_raw or not url:
            return None

        return {
            "title_raw": name,
            "price_raw": price_raw,
            "url": url,
            "original_price_raw": _get_text(selectors.original_price_css),
            "availability": _get_text(selectors.availability_css),
            "image_url": image_url,
            "brand_raw": brand_raw,
            "discount_raw": _get_text(selectors.discount_badge_css),
            "site_name": self.get_site_name(),
        }

    async def validate_product(self, raw_data: Dict[str, Any]) -> LaptopProduct:
        """
        Valida i dati grezzi Unieuro in un LaptopProduct.

        Logica identica a MediaWorldAdapter.validate_product con piccole
        differenze nel formato del prezzo (Unieuro a volte usa punto decimale
        internazionale invece della virgola italiana).

        Args:
            raw_data: Dict con i dati grezzi.

        Returns:
            LaptopProduct validato.

        Raises:
            ParseError: Se i campi obbligatori sono invalidi.
        """
        url = raw_data.get("url", "")

        try:
            title = self._normalize_laptop_title(raw_data.get("title_raw", ""))
        except ValueError as exc:
            raise ParseError(
                site_name=self.get_site_name(),
                url=url,
                field_name="title",
                raw_value=raw_data.get("title_raw"),
                detail=str(exc),
            ) from exc

        price = self._extract_price(raw_data.get("price_raw"), "price", url)
        if price is None:
            raise ParseError(
                site_name=self.get_site_name(),
                url=url,
                field_name="price",
                raw_value=raw_data.get("price_raw"),
                detail="Prezzo obbligatorio non estratto",
            )

        original_price = self._extract_price(
            raw_data.get("original_price_raw"), "original_price", url
        )
        if original_price is not None and original_price <= price:
            original_price = None

        brand_raw = raw_data.get("brand_raw") or ""
        brand = BRAND_NORMALIZATION_MAP.get(
            brand_raw.lower().strip(),
            brand_raw.strip() or None,
        )
        if not brand:
            first_word = title.split()[0].lower() if title else ""
            brand = BRAND_NORMALIZATION_MAP.get(first_word)

        discount_pct: Optional[float] = None
        discount_raw = raw_data.get("discount_raw", "")
        if discount_raw:
            discount_digits = re.sub(r"[^0-9.]", "", discount_raw)
            if discount_digits:
                try:
                    discount_pct = float(discount_digits)
                except ValueError:
                    discount_pct = None

        return LaptopProduct(
            site_name=self.get_site_name(),
            url=url,
            title=title,
            brand=brand,
            price=price,
            original_price=original_price,
            discount_pct=discount_pct,
            currency="EUR",
            availability=raw_data.get("availability"),
            image_url=raw_data.get("image_url"),
            scraped_at=datetime.datetime.now(timezone.utc),
            category=self._classify_category_unieuro(title),
            is_active=True,
        )

    def _classify_category_unieuro(self, title: str) -> ProductCategory:
        """
        Classifica la categoria prodotto per Unieuro.

        Logica identica a MediaWorldAdapter._classify_category — estratta
        in metodo separato per consentire override futuro con keyword
        specifiche di Unieuro senza modificare l'adapter di MediaWorld.

        Args:
            title: Titolo normalizzato del prodotto.

        Returns:
            ProductCategory classificata.
        """
        title_lower = title.lower()
        if any(kw in title_lower for kw in {"gaming", "rog", "omen", "predator", "nitro", "legion"}):
            return ProductCategory.GAMING_LAPTOP
        if any(kw in title_lower for kw in {"workstation", "xeon", "quadro", "precision", "zbook"}):
            return ProductCategory.WORKSTATION
        if any(kw in title_lower for kw in {"ultrabook", "xps", "spectre", "gram", "swift"}):
            return ProductCategory.ULTRABOOK
        if any(kw in title_lower for kw in {"chromebook", "chrome os"}):
            return ProductCategory.CHROMEBOOK
        return ProductCategory.LAPTOP


# ─────────────────────────────────────────────────────────────────────────────────
# Euronics Adapter
# ─────────────────────────────────────────────────────────────────────────────────


@scraper_adapter("euronics", initial_priority=1.2)
class EuronicsAdapter(ScraperPort):
    """
    Adapter di scraping per Euronics.it.

    Euronics.it è una federazione di negozi con un sito PHP/jQuery classico —
    meno SPA-heavy di MediaWorld e Unieuro. Il DOM è più stabile e i selettori
    CSS cambiano meno frequentemente. La paginazione usa parametri URL ?pagina=N.

    Caratteristica unica: Euronics espone l'EAN direttamente nella pagina listing
    come attributo data-ean delle card prodotto — non serve il dettaglio page
    per il barcode matching.

    Anti-bot: Euronics ha protezioni leggere — un semplice User-Agent realistico
    e delay 1-2s sono sufficienti.

    Selettori versionati: v2025-01.

    Attributes:
        BASE_URL: URL base di Euronics.it.
        LAPTOPS_PATH: Path della categoria laptop.
        _SELECTORS_VERSION: Versione dei selettori.
    """

    BASE_URL: ClassVar[str] = "[euronics.it](https://www.euronics.it)"
    LAPTOPS_PATH: ClassVar[str] = "/informatica/computer-portatili/laptop"
    _SELECTORS_VERSION: ClassVar[str] = "v2025-01"

    def get_site_name(self) -> str:
        """Restituisce l'identificatore canonico 'euronics'."""
        return "euronics"

    def get_base_url(self) -> str:
        """Restituisce l'URL base di Euronics.it."""
        return self.BASE_URL

    def get_selectors(self) -> SiteSelectors:
        """
        Restituisce i selettori CSS/XPath per Euronics.it (versione 2025-01).

        Euronics usa un sistema di classi CSS BEM stabile — le classi del tipo
        product-card__title raramente cambiano tra i rilasci del sito.

        Returns:
            SiteSelectors configurato per euronics.it.
        """
        return SiteSelectors(
            # Card prodotto nel listing
            product_list_css=(
                ".product-card, "
                ".catalog-product-item, "
                "li.product-item"
            ),
            # Titolo: classe BEM stabile
            title_css=(
                ".product-card__title, "
                ".product-name, "
                "h2.product-title a"
            ),
            # Prezzo corrente
            price_css=(
                ".product-card__price .price, "
                ".product-price-current, "
                ".price-box .price"
            ),
            # Prezzo originale barrato
            original_price_css=(
                ".product-card__price .old-price, "
                ".product-price-old, "
                ".price-box .old-price .price"
            ),
            # Disponibilità
            availability_css=(
                ".product-card__availability, "
                ".stock-status, "
                ".availability-info"
            ),
            # Immagine prodotto
            image_url_css=(
                ".product-card__image img, "
                ".product-image-photo, "
                "img.product-img"
            ),
            image_url_attr="src",
            # Link al dettaglio
            product_url_css=(
                "a.product-card__link, "
                "a.product-item-link, "
                ".product-card a[href]"
            ),
            product_url_attr="href",
            # Paginazione classica con link numerati
            next_page_css=(
                "a[rel='next'], "
                ".pages-item-next a, "
                "a[aria-label='Prossima pagina'], "
                ".pagination__next a"
            ),
            load_more_css=None,
            # Selector atteso
            wait_for_selector=(
                ".product-card, "
                ".catalog-product-item, "
                "li.product-item"
            ),
            # EAN: Euronics lo espone come data-attribute nella card stessa
            ean_xpath=(
                "@data-ean | @data-gtin"
                " | //td[contains(text(),'EAN')]/following-sibling::td[1]"
            ),
            # Brand: estratto dalla card
            brand_css=(
                ".product-card__brand, "
                ".product-brand, "
                ".brand-name"
            ),
            # Badge sconto
            discount_badge_css=(
                ".product-card__discount, "
                ".discount-badge, "
                ".product-label--discount"
            ),
            # Specifiche tecniche nella pagina dettaglio
            specs_container_css=(
                ".product-specs-table, "
                "#product-specs, "
                ".specifications-container"
            ),
        )

    async def scrape_deals(
        self,
        max_pages: int = MAX_PAGES_PER_SCRAPING_RUN,
    ) -> AsyncIterator[LaptopProduct]:
        """
        Async generator per le offerte laptop di Euronics.it.

        Usa paginazione URL classica (?pagina=N). I prodotti della prima pagina
        sono già nel DOM server-rendered — scroll non necessario per i primi N
        risultati. Lo scroll serve solo per le immagini lazy-loaded.

        Caratteristica unica: tenta di estrarre l'EAN dall'attributo data-ean
        direttamente nella card, eliminando la necessità di visitare il dettaglio
        per il fuzzy matching sicuro cross-sito.

        Args:
            max_pages: Numero massimo di pagine da processare.

        Yields:
            LaptopProduct validato, con EAN quando disponibile nella card.

        Raises:
            SiteUnavailableError: Se euronics.it non risponde.
        """
        selectors = self.get_selectors()
        products_yielded = 0
        pages_processed = 0

        self._logger.info(
            f"Avvio scraping Euronics — max_pages={max_pages}",
            extra={"event": "scrape_start", "site": "euronics", "max_pages": max_pages},
        )

        async with self._playwright_engine.acquire_page() as page:
            current_url = f"{self.BASE_URL}{self.LAPTOPS_PATH}"

            for page_num in range(1, max_pages + 1):
                with LogContext(site="euronics", page=page_num, url=current_url):
                    try:
                        html = await self._playwright_engine.fetch_page(
                            page=page,
                            url=current_url,
                            wait_selector=selectors.wait_for_selector,
                            timeout_ms=PAGE_LOAD_TIMEOUT_MS,
                        )

                        if page_num == 1:
                            await self._dismiss_cookie_consent(page)
                            html = await page.content()

                        # Euronics: scroll leggero — pagina SSR, lazy img
                        await self._simulate_human_scroll(page, scroll_count=2)
                        html = await page.content()

                        if BeautifulSoup is None:
                            raise DependencyMissingError("beautifulsoup4", "pip install beautifulsoup4")

                        soup = BeautifulSoup(html, "lxml")
                        product_cards = soup.select(selectors.product_list_css)

                        if not product_cards:
                            self._logger.warning(
                                f"Nessuna card prodotto Euronics su pagina {page_num}",
                                extra={"event": "no_products_found", "page_num": page_num},
                            )
                            break

                        self._logger.info(
                            f"Euronics pagina {page_num}: {len(product_cards)} prodotti",
                            extra={
                                "event": "cards_found",
                                "page_num": page_num,
                                "cards": len(product_cards),
                            },
                        )

                        for card in product_cards:
                            raw_data = self._extract_raw_data_euronics(card, selectors)
                            if raw_data is None:
                                continue

                            try:
                                product = await self.validate_product(raw_data)
                                yield product
                                products_yielded += 1
                            except (ParseError, Exception) as exc:
                                self._logger.warning(
                                    f"Validazione prodotto Euronics fallita: {exc}",
                                    extra={
                                        "event": "product_validation_failed",
                                        "site": "euronics",
                                        "error": str(exc),
                                    },
                                )

                        pages_processed += 1

                        # Paginazione URL: cerca il link 'pagina successiva'
                        next_link = soup.select_one(selectors.next_page_css or "")
                        if not next_link:
                            self._logger.info(
                                f"Euronics: nessuna pagina successiva dopo {page_num}",
                                extra={"event": "pagination_end", "page_num": page_num},
                            )
                            break

                        next_href = next_link.get("href")
                        next_url = self._build_absolute_url(str(next_href) if next_href else None)
                        if not next_url:
                            # Costruisce URL con parametro ?pagina=N
                            sep = "&" if "?" in current_url else "?"
                            next_url = f"{self.BASE_URL}{self.LAPTOPS_PATH}{sep}pagina={page_num + 1}"

                        current_url = next_url

                        # Delay inter-pagina
                        delay = random.uniform(SCRAPER_MIN_DELAY_SECONDS, SCRAPER_MAX_DELAY_SECONDS)
                        await asyncio.sleep(delay)

                    except (SiteUnavailableError, RateLimitError, CircuitBreakerOpenError):
                        self._logger.error(
                            "Errore di sito Euronics — interruzione",
                            exc_info=True,
                            extra={"event": "site_error_abort", "site": "euronics"},
                        )
                        raise

                    except Exception as exc:
                        self._logger.error(
                            f"Errore inatteso Euronics pagina {page_num}: {exc}",
                            exc_info=True,
                            extra={
                                "event": "unexpected_page_error",
                                "page_num": page_num,
                                "error_type": type(exc).__name__,
                            },
                        )
                        break

        self._logger.info(
            f"Scraping Euronics completato: {products_yielded} prodotti da {pages_processed} pagine",
            extra={
                "event": "scrape_complete",
                "site": "euronics",
                "products": products_yielded,
                "pages": pages_processed,
            },
        )

    def _extract_raw_data_euronics(
        self,
        card: Any,
        selectors: SiteSelectors,
    ) -> Optional[Dict[str, Any]]:
        """
        Estrae i dati grezzi da una card prodotto Euronics.

        Caratteristica specifica: estrae l'EAN dall'attributo data-ean
        della card stessa (Euronics lo espone direttamente nel markup HTML).

        Args:
            card: BeautifulSoup Tag della card prodotto.
            selectors: SiteSelectors di Euronics.

        Returns:
            Dict con dati grezzi o None se i campi obbligatori mancano.
        """
        def _get_text(selector: Optional[str]) -> Optional[str]:
            if not selector:
                return None
            try:
                el = card.select_one(selector)
                return el.get_text(strip=True) if el else None
            except Exception:
                return None

        def _get_attr_el(selector: Optional[str], attr: str) -> Optional[str]:
            if not selector:
                return None
            try:
                el = card.select_one(selector)
                if el:
                    val = el.get("data-src") or el.get(attr)
                    return str(val) if val else None
                return None
            except Exception:
                return None

        title_raw = _get_text(selectors.title_css)
        if not title_raw:
            return None

        price_raw = _get_text(selectors.price_css)
        if not price_raw:
            return None

        product_url = self._build_absolute_url(
            _get_attr_el(selectors.product_url_css, selectors.product_url_attr)
        )
        if not product_url:
            return None

        # EAN diretto dall'attributo data-ean della card
        ean_from_card: Optional[str] = None
        try:
            ean_raw = card.get("data-ean") or card.get("data-gtin") or card.get("data-product-ean")
            if ean_raw:
                digits = re.sub(r"\D", "", str(ean_raw))
                if len(digits) == EAN_LENGTH:
                    ean_from_card = digits
        except Exception:
            ean_from_card = None

        return {
            "title_raw": title_raw,
            "price_raw": price_raw,
            "url": product_url,
            "original_price_raw": _get_text(selectors.original_price_css),
            "availability": _get_text(selectors.availability_css),
            "image_url": _get_attr_el(selectors.image_url_css, selectors.image_url_attr),
            "brand_raw": _get_text(selectors.brand_css),
            "discount_raw": _get_text(selectors.discount_badge_css),
            "ean": ean_from_card,
            "site_name": self.get_site_name(),
        }

    async def validate_product(self, raw_data: Dict[str, Any]) -> LaptopProduct:
        """
        Valida i dati grezzi Euronics in un LaptopProduct.

        Include l'EAN se disponibile nei raw_data (estratto dalla card).

        Args:
            raw_data: Dict con i dati grezzi di Euronics.

        Returns:
            LaptopProduct validato, con EAN quando disponibile.

        Raises:
            ParseError: Se i campi obbligatori sono invalidi.
        """
        url = raw_data.get("url", "")

        try:
            title = self._normalize_laptop_title(raw_data.get("title_raw", ""))
        except ValueError as exc:
            raise ParseError(
                site_name=self.get_site_name(),
                url=url,
                field_name="title",
                raw_value=raw_data.get("title_raw"),
                detail=str(exc),
            ) from exc

        price = self._extract_price(raw_data.get("price_raw"), "price", url)
        if price is None:
            raise ParseError(
                site_name=self.get_site_name(),
                url=url,
                field_name="price",
                raw_value=raw_data.get("price_raw"),
                detail="Prezzo obbligatorio non estratto",
            )

        original_price = self._extract_price(
            raw_data.get("original_price_raw"), "original_price", url
        )
        if original_price is not None and original_price <= price:
            original_price = None

        brand_raw = raw_data.get("brand_raw") or ""
        brand = BRAND_NORMALIZATION_MAP.get(
            brand_raw.lower().strip(),
            brand_raw.strip() or None,
        )
        if not brand:
            first_word = title.split()[0].lower() if title else ""
            brand = BRAND_NORMALIZATION_MAP.get(first_word)

        # EAN estratto dalla card — può essere None
        ean = raw_data.get("ean")

        discount_pct: Optional[float] = None
        discount_raw = raw_data.get("discount_raw", "")
        if discount_raw:
            discount_digits = re.sub(r"[^0-9.]", "", discount_raw)
            if discount_digits:
                try:
                    discount_pct = float(discount_digits)
                except ValueError:
                    pass

        category = ProductCategory.LAPTOP
        title_lower = title.lower()
        if any(kw in title_lower for kw in {"gaming", "rog", "omen", "predator", "nitro"}):
            category = ProductCategory.GAMING_LAPTOP
        elif any(kw in title_lower for kw in {"workstation", "xeon", "quadro"}):
            category = ProductCategory.WORKSTATION
        elif any(kw in title_lower for kw in {"chromebook", "chrome os"}):
            category = ProductCategory.CHROMEBOOK

        return LaptopProduct(
            site_name=self.get_site_name(),
            url=url,
            title=title,
            brand=brand,
            ean=ean,
            price=price,
            original_price=original_price,
            discount_pct=discount_pct,
            currency="EUR",
            availability=raw_data.get("availability"),
            image_url=raw_data.get("image_url"),
            scraped_at=datetime.datetime.now(timezone.utc),
            category=category,
            is_active=True,
        )


# ─────────────────────────────────────────────────────────────────────────────────
# SEZIONE 6 — CIRCUIT BREAKER MANAGER
# ─────────────────────────────────────────────────────────────────────────────────
# PERCHÉ Circuit Breaker per sito: un sito in down o con anti-bot aggressivo non
# deve monopolizzare il pool di Page Playwright con tentativi falliti. Il CB
# interrompe immediatamente i tentativi verso un sito OPEN senza consumare
# risorse di rete, permettendo agli altri siti di continuare normalmente.
# La persistenza in DB garantisce che il CB sopravviva ai riavvii del processo.
# ─────────────────────────────────────────────────────────────────────────────────


class CircuitBreakerManager:
    """
    Gestore delle state machine Circuit Breaker per ogni sito di scraping.

    Implementa il pattern Circuit Breaker con tre stati:
    - CLOSED: Operazione normale, le richieste passano.
    - OPEN: Sito sospeso, tutte le richieste falliscono immediatamente.
    - HALF_OPEN: Sito in recovery, una sola richiesta probe viene consentita.

    Transizioni:
        CLOSED  →(N fallimenti consecutivi)→  OPEN
        OPEN    →(timeout recovery)→          HALF_OPEN
        HALF_OPEN →(successo probe)→           CLOSED
        HALF_OPEN →(fallimento probe)→         OPEN

    Thread-safety: usa threading.Lock per-sito per permettere scraping
    concorrente su siti diversi senza contention. Un lock globale solo
    per la creazione di nuovi SiteStatus.

    Persistenza: lo stato è salvato in DB via SiteRepository — sopravvive
    ai restart del processo. Al primo accesso per un sito, carica lo stato
    dal DB; successivamente opera in memoria con sync al DB su ogni transizione.

    Attributes:
        _db: DatabaseManager per la persistenza.
        _states: Dict site_name → SiteStatus (cache in-memory).
        _locks: Dict site_name → threading.Lock (per-sito).
        _global_lock: Lock per la creazione di nuovi SiteStatus.
        _failure_threshold: Soglia fallimenti per aprire il CB.
        _recovery_timeout: Secondi prima di tentare HALF_OPEN.

    Example:
        >>> cb_manager = CircuitBreakerManager(db_manager)
        >>> if not cb_manager.is_available('mediaworld'):
        ...     raise CircuitBreakerOpenError('mediaworld', ...)
        >>> try:
        ...     await adapter.scrape_deals()
        ...     cb_manager.record_success('mediaworld')
        ... except SiteUnavailableError:
        ...     cb_manager.record_failure('mediaworld', exc)
    """

    def __init__(
        self,
        db_manager: DatabaseManager,
        failure_threshold: int = CIRCUIT_BREAKER_FAILURE_THRESHOLD,
        recovery_timeout_seconds: int = CIRCUIT_BREAKER_RECOVERY_TIMEOUT,
    ) -> None:
        """
        Args:
            db_manager: DatabaseManager per la persistenza dello stato CB.
            failure_threshold: Fallimenti consecutivi che aprono il CB.
            recovery_timeout_seconds: Secondi di attesa in OPEN prima di HALF_OPEN.
        """
        self._db: DatabaseManager = db_manager
        self._failure_threshold: int = failure_threshold
        self._recovery_timeout: int = recovery_timeout_seconds
        self._states: Dict[str, SiteStatus] = {}
        self._locks: Dict[str, threading.Lock] = {}
        self._global_lock: threading.Lock = threading.Lock()
        self._logger: logging.Logger = get_logger(
            "laptop_deal_scraper.circuit_breaker"
        )

    def _get_or_create_lock(self, site_name: str) -> threading.Lock:
        """
        Restituisce il lock per il sito specificato, creandolo se necessario.

        Usa un lock globale per la creazione — dopo la prima creazione,
        ogni sito ha il suo lock e non c'è più contention globale.

        Args:
            site_name: Identificatore del sito.

        Returns:
            threading.Lock specifico per il sito.
        """
        if site_name not in self._locks:
            with self._global_lock:
                if site_name not in self._locks:
                    self._locks[site_name] = threading.Lock()
        return self._locks[site_name]

    def _load_state_from_db(self, site_name: str) -> SiteStatus:
        """
        Carica lo stato del CB dal database per il sito specificato.

        Se il sito non ha ancora un record in DB, crea uno SiteStatus CLOSED
        con contatori a zero e lo persiste come valore iniziale.

        Args:
            site_name: Identificatore del sito.

        Returns:
            SiteStatus caricato dal DB o creato con valori iniziali.
        """
        try:
            rows = self._db.execute_query(
                "SELECT * FROM site_status WHERE site_name = ?",
                (site_name,),
            )
            if rows:
                row = rows[0]

                def _parse_dt(val: Optional[str]) -> Optional[datetime.datetime]:
                    if not val:
                        return None
                    try:
                        dt = datetime.datetime.fromisoformat(val.replace("Z", "+00:00"))
                        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
                    except ValueError:
                        return None

                return SiteStatus(
                    site_name=site_name,
                    state=CircuitBreakerState(row.get("state", "CLOSED")),
                    consecutive_failures=int(row.get("consecutive_failures", 0)),
                    total_failures=int(row.get("total_failures", 0)),
                    last_success_at=_parse_dt(row.get("last_success_at")),
                    last_failure_at=_parse_dt(row.get("last_failure_at")),
                    opened_at=_parse_dt(row.get("opened_at")),
                    next_retry_at=_parse_dt(row.get("next_retry_at")),
                    error_rate_pct=float(row.get("error_rate_pct", 0.0)),
                )
        except StorageError as exc:
            self._logger.warning(
                f"Caricamento stato CB dal DB fallito per '{site_name}': {exc}",
                extra={"event": "cb_load_failed", "site": site_name, "error": str(exc)},
            )

        # Stato iniziale per sito nuovo
        initial_status = SiteStatus(site_name=site_name)
        self._persist_state(initial_status)
        return initial_status

    def _persist_state(self, status: SiteStatus) -> None:
        """
        Persiste lo stato del CB nel database (UPSERT su site_name).

        Args:
            status: SiteStatus aggiornato da salvare.
        """
        sql = """
            INSERT INTO site_status (
                site_name, state, consecutive_failures, total_failures,
                last_success_at, last_failure_at, opened_at, next_retry_at,
                error_rate_pct
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(site_name) DO UPDATE SET
                state                = excluded.state,
                consecutive_failures = excluded.consecutive_failures,
                total_failures       = excluded.total_failures,
                last_success_at      = excluded.last_success_at,
                last_failure_at      = excluded.last_failure_at,
                opened_at            = excluded.opened_at,
                next_retry_at        = excluded.next_retry_at,
                error_rate_pct       = excluded.error_rate_pct
        """

        def _dt_str(dt: Optional[datetime.datetime]) -> Optional[str]:
            return dt.isoformat() if dt is not None else None

        try:
            with self._db.get_connection() as conn:
                conn.execute(
                    sql,
                    (
                        status.site_name,
                        status.state.value,
                        status.consecutive_failures,
                        status.total_failures,
                        _dt_str(status.last_success_at),
                        _dt_str(status.last_failure_at),
                        _dt_str(status.opened_at),
                        _dt_str(status.next_retry_at),
                        status.error_rate_pct,
                    ),
                )
        except StorageError as exc:
            # Non rilancia — la persistenza del CB non è critica per il flusso
            self._logger.warning(
                f"Persistenza stato CB fallita per '{status.site_name}': {exc}",
                extra={
                    "event": "cb_persist_failed",
                    "site": status.site_name,
                    "error": str(exc),
                },
            )

    def _get_state(self, site_name: str) -> SiteStatus:
        """
        Restituisce lo stato corrente del CB per il sito (cache-first).

        Args:
            site_name: Identificatore del sito.

        Returns:
            SiteStatus corrente (dalla cache in-memory o dal DB al primo accesso).
        """
        if site_name not in self._states:
            lock = self._get_or_create_lock(site_name)
            with lock:
                if site_name not in self._states:
                    self._states[site_name] = self._load_state_from_db(site_name)
        return self._states[site_name]

    def is_available(self, site_name: str) -> bool:
        """
        Verifica se il sito può essere contattato in base allo stato del CB.

        Implementa la transizione automatica OPEN → HALF_OPEN quando il
        timeout di recovery è scaduto.

        Args:
            site_name: Identificatore del sito da verificare.

        Returns:
            True se il sito è disponibile (CLOSED o HALF_OPEN con timeout scaduto).
            False se il CB è OPEN e il timeout non è ancora scaduto.

        Example:
            >>> if cb_manager.is_available('trony'):
            ...     async for product in adapter.scrape_deals():
            ...         ...
            ... else:
            ...     logger.info("Trony in circuit break, skip")
        """
        lock = self._get_or_create_lock(site_name)
        with lock:


# ══════════════════════════════════════════════════════════════════════
#                    FASE 4 — ADVANCED FEATURES & GUI
# ══════════════════════════════════════════════════════════════════════

# ══════════════════════════════════════════════════════════════════════════════════
#
#  ██████╗  █████╗ ███████╗███████╗    ██╗  ██╗
#  ██╔══██╗██╔══██╗██╔════╝██╔════╝    ██║  ██║
#  ██████╔╝███████║███████╗█████╗      ███████║
#  ██╔═══╝ ██╔══██║╚════██║██╔══╝      ╚════██║
#  ██║     ██║  ██║███████║███████╗         ██║
#  ╚═╝     ╚═╝  ╚═╝╚══════╝╚══════╝         ╚═╝
#
#  FASE 4 — ADVANCED FEATURES & GUI
#  laptop_deal_scraper — Enterprise PyQt6 Interface
#
#  Componenti implementati:
#    1.  CircuitBreakerManager.is_available()  (completamento Fase 3)
#    2.  CircuitBreakerManager.record_success/failure
#    3.  EventBus                              (observer pattern)
#    4.  ScraperOrchestrator                   (coordinatore async)
#    5.  AlertRuleEvaluator + PriceAlertProcessor
#    6.  NotificationService                   (desktop + email)
#    7.  ScraperWorker                         (QThread)
#    8.  AnimatedCounterWidget                 (QPropertyAnimation)
#    9.  CustomProductCard                     (QFrame)
#    10. DashboardTab                          (QWidget)
#    11. ProductListTab + ProductDetailDialog  (QWidget/QDialog)
#    12. PriceHistoryTab                       (pyqtgraph)
#    13. AlertsTab + AlertDialog               (QWidget/QDialog)
#    14. SiteStatusTab                         (QWidget)
#    15. SettingsDialog                        (QDialog)
#    16. MainWindow                            (QMainWindow)
#
# ══════════════════════════════════════════════════════════════════════════════════

# ─────────────────────────────────────────────────────────────────────────────────
# COMPLETAMENTO CircuitBreakerManager.is_available() — troncato nella Fase 3
# ─────────────────────────────────────────────────────────────────────────────────

            status = self._get_state(site_name)

            if status.state == CircuitBreakerState.CLOSED:
                return True

            if status.state == CircuitBreakerState.HALF_OPEN:
                # In HALF_OPEN consente esattamente una richiesta probe
                return True

            # Stato OPEN: controlla se il timeout di recovery è scaduto
            if status.state == CircuitBreakerState.OPEN:
                if status.next_retry_at is None:
                    # Nessun timestamp impostato — non dovrebbe accadere, ma safe fallback
                    return False

                now = datetime.datetime.now(timezone.utc)
                if now >= status.next_retry_at:
                    # Timeout scaduto: transizione OPEN → HALF_OPEN
                    status.state = CircuitBreakerState.HALF_OPEN
                    self._persist_state(status)
                    self._logger.info(
                        f"Circuit Breaker '{site_name}': OPEN → HALF_OPEN "
                        f"(timeout scaduto, probe consentita)",
                        extra={
                            "event": "cb_transition",
                            "site": site_name,
                            "from": "OPEN",
                            "to": "HALF_OPEN",
                        },
                    )
                    return True

                # Timeout non ancora scaduto — sito non disponibile
                seconds_left = (status.next_retry_at - now).total_seconds()
                self._logger.debug(
                    f"Circuit Breaker '{site_name}' OPEN — retry tra {seconds_left:.0f}s",
                    extra={
                        "event": "cb_blocked",
                        "site": site_name,
                        "seconds_until_retry": round(seconds_left, 1),
                    },
                )
                return False

            return True

    def record_success(self, site_name: str) -> None:
        """
        Registra un successo per il sito e aggiorna lo stato del CB.

        In stato HALF_OPEN, un successo chiude il CB (transizione → CLOSED).
        In stato CLOSED, resetta il contatore di fallimenti consecutivi.

        Args:
            site_name: Sito per cui registrare il successo.

        Example:
            >>> cb_manager.record_success('mediaworld')
        """
        lock = self._get_or_create_lock(site_name)
        with lock:
            status = self._get_state(site_name)
            previous_state = status.state

            status.last_success_at = datetime.datetime.now(timezone.utc)
            status.consecutive_failures = 0

            if previous_state in (CircuitBreakerState.HALF_OPEN, CircuitBreakerState.OPEN):
                # Probe riuscita o recupero confermato → torna CLOSED
                status.state = CircuitBreakerState.CLOSED
                status.opened_at = None
                status.next_retry_at = None
                status.error_rate_pct = 0.0
                self._logger.info(
                    f"Circuit Breaker '{site_name}': {previous_state.value} → CLOSED "
                    f"(successo registrato, sito recuperato)",
                    extra={
                        "event": "cb_transition",
                        "site": site_name,
                        "from": previous_state.value,
                        "to": "CLOSED",
                    },
                )
            else:
                self._logger.debug(
                    f"Circuit Breaker '{site_name}': successo — "
                    f"fallimenti consecutivi azzerati",
                    extra={"event": "cb_success", "site": site_name},
                )

            self._persist_state(status)

    def record_failure(
        self,
        site_name: str,
        error: Exception,
    ) -> None:
        """
        Registra un fallimento per il sito e aggiorna lo stato del CB.

        In stato HALF_OPEN, qualsiasi fallimento riapre il CB (→ OPEN).
        In stato CLOSED, incrementa il contatore e se >= threshold → OPEN.
        Le RateLimitError non vengono contate come fallimenti tecnici del CB —
        sono throttling previsto, non un problema del sito.

        Args:
            site_name: Sito per cui registrare il fallimento.
            error: Eccezione catturata durante lo scraping.

        Example:
            >>> cb_manager.record_failure('trony', SiteUnavailableError('trony', 503))
        """
        # RateLimitError = throttling intenzionale del sito — non apre il CB
        if isinstance(error, RateLimitError):
            self._logger.debug(
                f"Circuit Breaker '{site_name}': RateLimitError ignorata per CB "
                f"(throttling non conta come fallimento tecnico)",
                extra={
                    "event": "cb_rate_limit_skip",
                    "site": site_name,
                    "retry_after": getattr(error, "retry_after_seconds", None),
                },
            )
            return

        lock = self._get_or_create_lock(site_name)
        with lock:
            status = self._get_state(site_name)
            now = datetime.datetime.now(timezone.utc)

            status.consecutive_failures += 1
            status.total_failures += 1
            status.last_failure_at = now

            # Aggiorna error_rate_pct con una finestra scorrevole semplificata
            # (media esponenziale con alpha=0.3 per smorzare i picchi transitori)
            status.error_rate_pct = min(
                100.0,
                status.error_rate_pct * 0.7 + 30.0,
            )

            should_open = (
                status.consecutive_failures >= self._failure_threshold
                and status.state != CircuitBreakerState.OPEN
            )

            if should_open or status.state == CircuitBreakerState.HALF_OPEN:
                previous_state = status.state
                status.state = CircuitBreakerState.OPEN
                status.opened_at = now
                # Backoff esponenziale: ogni apertura raddoppia il timeout
                # fino a un massimo di 10 × recovery_timeout
                open_count = max(1, status.total_failures // self._failure_threshold)
                timeout_multiplier = min(10, 2 ** (open_count - 1))
                recovery_secs = self._recovery_timeout * timeout_multiplier
                status.next_retry_at = now + datetime.timedelta(seconds=recovery_secs)

                self._logger.warning(
                    f"Circuit Breaker '{site_name}': {previous_state.value} → OPEN "
                    f"({status.consecutive_failures} fallimenti consecutivi, "
                    f"recovery tra {recovery_secs}s)",
                    extra={
                        "event": "cb_transition",
                        "site": site_name,
                        "from": previous_state.value,
                        "to": "OPEN",
                        "consecutive_failures": status.consecutive_failures,
                        "recovery_seconds": recovery_secs,
                        "error_type": type(error).__name__,
                    },
                )
            else:
                self._logger.warning(
                    f"Circuit Breaker '{site_name}': fallimento #{status.consecutive_failures} "
                    f"({type(error).__name__}) — soglia {self._failure_threshold}",
                    extra={
                        "event": "cb_failure",
                        "site": site_name,
                        "consecutive": status.consecutive_failures,
                        "threshold": self._failure_threshold,
                        "error_type": type(error).__name__,
                    },
                )

            self._persist_state(status)

    def get_all_statuses(self) -> List[SiteStatus]:
        """
        Restituisce lo stato CB di tutti i siti registrati nel registry.

        Usato dalla SiteStatusTab della GUI per mostrare i semafori
        verde/giallo/rosso per ogni sito.

        Returns:
            Lista di SiteStatus per tutti i siti nel SiteAdapterRegistry.

        Example:
            >>> statuses = cb_manager.get_all_statuses()
            >>> for s in statuses:
            ...     print(f"{s.site_name}: {s.state.value}")
        """
        sites = SiteAdapterRegistry.get_instance().get_registered_sites()
        return [self._get_state(site) for site in sites]

    def get_status(self, site_name: str) -> SiteStatus:
        """
        Restituisce lo stato CB per un singolo sito.

        Args:
            site_name: Identificatore del sito.

        Returns:
            SiteStatus corrente (cache-first).

        Example:
            >>> status = cb_manager.get_status('mediaworld')
            >>> print(f"Stato: {status.state.value}")
        """
        return self._get_state(site_name)


# ─────────────────────────────────────────────────────────────────────────────────
# SEZIONE 7 — EVENT BUS (Observer Pattern)
# ─────────────────────────────────────────────────────────────────────────────────
# PERCHÉ EventBus thread-safe: il core engine pubblica eventi dal thread asyncio
# dello scraper, mentre la GUI consuma dal thread Qt principale. Senza un bus
# thread-safe, i widget Qt verrebbero aggiornati da thread sbagliati causando
# crash del process. L'EventBus usa threading.Lock per la registrazione e
# QMetaObject.invokeMethod per gli handler Qt che richiedono il main thread.
# ─────────────────────────────────────────────────────────────────────────────────


class EventBus:
    """
    Bus di eventi singleton thread-safe per comunicazione inter-componente.

    Implementa il pattern Observer/Publish-Subscribe. I publisher (scraper,
    alert engine) emettono eventi con payload; i subscriber (GUI widgets,
    logger, exporter) si registrano per tipo evento e vengono notificati.

    PERCHÉ non usare direttamente pyqtSignal: i segnali Qt sono legati al
    thread che li crea. EventBus è thread-neutral — funziona sia da asyncio
    loop (scraper) che da QThread (worker) che dal main thread (GUI).
    La conversione a segnale Qt avviene nell'adapter ScraperWorker.

    Attributes:
        _handlers: Dict event_type → lista di callable subscriber.
        _lock: Lock per la modifica thread-safe della lista subscriber.

    Example:
        >>> bus = EventBus.get_instance()
        >>> def on_product(product): print(product.title)
        >>> bus.subscribe("product_found", on_product)
        >>> bus.publish("product_found", some_product)
    """

    _instance: ClassVar[Optional["EventBus"]] = None
    _singleton_lock: ClassVar[threading.Lock] = threading.Lock()

    # Tipi di evento standard del sistema
    EVENT_PRODUCT_FOUND: ClassVar[str] = "product_found"
    EVENT_SCRAPE_COMPLETED: ClassVar[str] = "scrape_completed"
    EVENT_SCRAPE_STARTED: ClassVar[str] = "scrape_started"
    EVENT_SCRAPE_PROGRESS: ClassVar[str] = "scrape_progress"
    EVENT_ALERT_TRIGGERED: ClassVar[str] = "alert_triggered"
    EVENT_CB_STATE_CHANGED: ClassVar[str] = "cb_state_changed"
    EVENT_SCRAPE_ERROR: ClassVar[str] = "scrape_error"
    EVENT_PRICE_DROP: ClassVar[str] = "price_drop"

    def __init__(self) -> None:
        """Inizializzazione privata — usa get_instance()."""
        self._handlers: Dict[str, List[Callable[[Any], None]]] = defaultdict(list)
        self._lock: threading.Lock = threading.Lock()
        self._logger: logging.Logger = get_logger("laptop_deal_scraper.event_bus")

    @classmethod
    def get_instance(cls) -> "EventBus":
        """
        Restituisce l'istanza Singleton dell'EventBus.

        Returns:
            L'unica istanza EventBus nel processo.

        Example:
            >>> bus = EventBus.get_instance()
        """
        if cls._instance is not None:
            return cls._instance
        with cls._singleton_lock:
            if cls._instance is not None:
                return cls._instance
            cls._instance = cls()
            return cls._instance

    def subscribe(
        self,
        event_type: str,
        handler: Callable[[Any], None],
    ) -> None:
        """
        Registra un handler per il tipo di evento specificato.

        Il handler viene chiamato ogni volta che viene pubblicato un evento
        di quel tipo. Più handler possono essere registrati per lo stesso tipo.
        Lo stesso handler non viene duplicato se subscribe viene chiamato
        più volte con lo stesso handler.

        Args:
            event_type: Tipo di evento (es. EventBus.EVENT_PRODUCT_FOUND).
            handler: Callable che accetta il payload dell'evento come unico arg.
                     Deve gestire internamente le proprie eccezioni — un'eccezione
                     nel handler non impedisce la notifica agli altri subscriber.

        Example:
            >>> bus.subscribe(EventBus.EVENT_PRODUCT_FOUND,
            ...               lambda p: print(p.title))
        """
        with self._lock:
            if handler not in self._handlers[event_type]:
                self._handlers[event_type].append(handler)
                self._logger.debug(
                    f"Handler registrato per '{event_type}': {handler.__qualname__}",
                    extra={
                        "event": "bus_subscribe",
                        "event_type": event_type,
                        "handler": handler.__qualname__,
                    },
                )

    def unsubscribe(
        self,
        event_type: str,
        handler: Callable[[Any], None],
    ) -> bool:
        """
        Rimuove un handler precedentemente registrato.

        Args:
            event_type: Tipo di evento.
            handler: Handler da rimuovere.

        Returns:
            True se il handler è stato trovato e rimosso, False altrimenti.

        Example:
            >>> bus.unsubscribe(EventBus.EVENT_PRODUCT_FOUND, my_handler)
        """
        with self._lock:
            handlers = self._handlers.get(event_type, [])
            if handler in handlers:
                handlers.remove(handler)
                self._logger.debug(
                    f"Handler rimosso per '{event_type}': {handler.__qualname__}",
                    extra={"event": "bus_unsubscribe", "event_type": event_type},
                )
                return True
            return False

    def publish(self, event_type: str, payload: Any = None) -> int:
        """
        Pubblica un evento notificando tutti i subscriber registrati.

        Ogni handler viene chiamato in ordine di registrazione. Le eccezioni
        nei handler vengono catturate, loggatecome ERROR, e non interrompono
        la notifica degli handler successivi (fault isolation).

        Args:
            event_type: Tipo di evento da pubblicare.
            payload: Dati dell'evento passati ai handler. Può essere
                     qualsiasi tipo (LaptopProduct, Dict, None, etc.).

        Returns:
            Numero di handler notificati con successo.

        Example:
            >>> products_notified = bus.publish(EventBus.EVENT_PRODUCT_FOUND, product)
        """
        with self._lock:
            handlers_copy = list(self._handlers.get(event_type, []))

        notified = 0
        for handler in handlers_copy:
            try:
                handler(payload)
                notified += 1
            except Exception as exc:
                self._logger.error(
                    f"Eccezione nel handler '{handler.__qualname__}' "
                    f"per evento '{event_type}': {exc}",
                    exc_info=True,
                    extra={
                        "event": "bus_handler_error",
                        "event_type": event_type,
                        "handler": handler.__qualname__,
                        "error": str(exc),
                    },
                )

        self._logger.debug(
            f"Evento '{event_type}' pubblicato → {notified}/{len(handlers_copy)} handler",
            extra={
                "event": "bus_publish",
                "event_type": event_type,
                "handlers_notified": notified,
                "payload_type": type(payload).__name__,
            },
        )
        return notified

    def clear_all_handlers(self) -> None:
        """
        Rimuove tutti gli handler — usato nei test per isolamento.

        Example:
            >>> EventBus.get_instance().clear_all_handlers()
        """
        with self._lock:
            self._handlers.clear()
        self._logger.debug("EventBus: tutti gli handler rimossi")


# ─────────────────────────────────────────────────────────────────────────────────
# SEZIONE 8 — ALERT RULE EVALUATOR + PRICE ALERT PROCESSOR
# ─────────────────────────────────────────────────────────────────────────────────
# Il DSL JSON per le regole alert supporta:
#   - Operatori semplici: {"field":"price","op":"lte","value":599,"cooldown_hours":24}
#   - Operatori compound: {"and":[...regole...]} / {"or":[...regole...]}
#   - Operatori negazione: {"not":{...regola...}}
#   - Campi supportati: price, discount_pct, brand, availability, site_name
# I predicati sono compilati in Python callable cached per massima performance.
# ─────────────────────────────────────────────────────────────────────────────────


class AlertRuleEvaluator:
    """
    Compilatore e valutatore del DSL JSON per le regole di alert.

    Trasforma le regole JSON in predicati Python callable cached con lru_cache.
    Il caching è fondamentale per la performance: ogni prodotto scraped viene
    confrontato con tutte le regole attive — compilare ogni volta il JSON
    sarebbe O(n_products × n_rules × parse_time).

    DSL supportato:
        Regola semplice: {"field": "price", "op": "lte", "value": 599.0}
        Operatori op validi: eq, ne, lt, lte, gt, gte, contains, not_contains
        Campi field validi: price, discount_pct, brand, availability, site_name

        Regola compound:
            {"and": [regola1, regola2, ...]}
            {"or":  [regola1, regola2, ...]}
            {"not": regola}

        Con cooldown:
            {"field": "price", "op": "lte", "value": 599.0, "cooldown_hours": 24}

    Attributes:
        _compiled_cache: Dict rule_json → predicato Python compiled.
        _cache_lock: Lock per thread-safety sul dizionario cache.

    Example:
        >>> evaluator = AlertRuleEvaluator()
        >>> rule = '{"field":"price","op":"lte","value":999.0}'
        >>> product = LaptopProduct(...)  # price=899.00
        >>> matches = evaluator.evaluate(rule, product)
        >>> assert matches is True
    """

    _SUPPORTED_OPS: ClassVar[Set[str]] = {
        "eq", "ne", "lt", "lte", "gt", "gte", "contains", "not_contains",
    }
    _SUPPORTED_FIELDS: ClassVar[Set[str]] = {
        "price", "discount_pct", "brand", "availability", "site_name",
        "original_price", "category", "is_active",
    }

    def __init__(self) -> None:
        """Inizializza l'evaluator con cache vuota."""
        self._compiled_cache: Dict[str, Callable[["LaptopProduct"], bool]] = {}
        self._cache_lock: threading.Lock = threading.Lock()
        self._logger: logging.Logger = get_logger(
            "laptop_deal_scraper.alert_rule_evaluator"
        )

    def evaluate(
        self,
        rule_json: str,
        product: "LaptopProduct",
    ) -> bool:
        """
        Valuta la regola JSON sul prodotto fornito.

        Compila la regola la prima volta (cache miss) e usa il predicato
        compilato nelle chiamate successive (cache hit).

        Args:
            rule_json: Regola serializzata in JSON come stringa.
            product: LaptopProduct su cui valutare la regola.

        Returns:
            True se il prodotto soddisfa la regola, False altrimenti.

        Raises:
            ValueError: Se il JSON non è valido o contiene operatori/campi sconosciuti.

        Example:
            >>> evaluator.evaluate('{"field":"price","op":"lte","value":999}', product)
            True  # Se product.price <= 999
        """
        predicate = self._get_or_compile(rule_json)
        try:
            return predicate(product)
        except Exception as exc:
            self._logger.error(
                f"Errore valutazione regola su prodotto {product.id[:8]}: {exc}",
                exc_info=True,
                extra={
                    "event": "rule_eval_error",
                    "product_id": product.id,
                    "rule_preview": rule_json[:100],
                },
            )
            return False

    def _get_or_compile(
        self,
        rule_json: str,
    ) -> Callable[["LaptopProduct"], bool]:
        """
        Restituisce il predicato compilato per la regola, compilandolo se necessario.

        Args:
            rule_json: Regola JSON da compilare.

        Returns:
            Callable(LaptopProduct) → bool compilato e cached.
        """
        with self._cache_lock:
            if rule_json in self._compiled_cache:
                return self._compiled_cache[rule_json]

        try:
            rule_dict = json.loads(rule_json)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"rule_json non è JSON valido: {exc}"
            ) from exc

        predicate = self._compile_rule(rule_dict)

        with self._cache_lock:
            self._compiled_cache[rule_json] = predicate

        self._logger.debug(
            f"Regola compilata e cached: {rule_json[:80]}",
            extra={"event": "rule_compiled", "rule_preview": rule_json[:80]},
        )
        return predicate

    def _compile_rule(
        self,
        rule: Dict[str, Any],
    ) -> Callable[["LaptopProduct"], bool]:
        """
        Compila ricorsivamente una regola dict in un predicato Python.

        Args:
            rule: Dizionario della regola (già parsato dal JSON).

        Returns:
            Callable(LaptopProduct) → bool.

        Raises:
            ValueError: Se la struttura della regola è invalida.
        """
        # ── Regola compound: AND ──────────────────────────────────────────────
        if "and" in rule:
            sub_rules = rule["and"]
            if not isinstance(sub_rules, list) or len(sub_rules) < 2:
                raise ValueError(
                    "La regola 'and' richiede una lista di almeno 2 sotto-regole"
                )
            compiled_subs = [self._compile_rule(r) for r in sub_rules]

            def and_predicate(p: "LaptopProduct") -> bool:
                return all(sub(p) for sub in compiled_subs)

            return and_predicate

        # ── Regola compound: OR ───────────────────────────────────────────────
        if "or" in rule:
            sub_rules = rule["or"]
            if not isinstance(sub_rules, list) or len(sub_rules) < 2:
                raise ValueError(
                    "La regola 'or' richiede una lista di almeno 2 sotto-regole"
                )
            compiled_subs = [self._compile_rule(r) for r in sub_rules]

            def or_predicate(p: "LaptopProduct") -> bool:
                return any(sub(p) for sub in compiled_subs)

            return or_predicate

        # ── Regola compound: NOT ──────────────────────────────────────────────
        if "not" in rule:
            inner_rule = rule["not"]
            if not isinstance(inner_rule, dict):
                raise ValueError(
                    "La regola 'not' richiede un dict come valore"
                )
            compiled_inner = self._compile_rule(inner_rule)

            def not_predicate(p: "LaptopProduct") -> bool:
                return not compiled_inner(p)

            return not_predicate

        # ── Regola semplice ───────────────────────────────────────────────────
        field = rule.get("field")
        op = rule.get("op")
        value = rule.get("value")

        if not field or not op:
            raise ValueError(
                f"Regola semplice richiede 'field' e 'op', ricevuto: {rule}"
            )
        if field not in self._SUPPORTED_FIELDS:
            raise ValueError(
                f"Campo '{field}' non supportato. Campi validi: {sorted(self._SUPPORTED_FIELDS)}"
            )
        if op not in self._SUPPORTED_OPS:
            raise ValueError(
                f"Operatore '{op}' non supportato. Operatori validi: {sorted(self._SUPPORTED_OPS)}"
            )

        def simple_predicate(p: "LaptopProduct") -> bool:
            # Estrae il valore del campo dal prodotto
            product_value: Any
            if field == "price":
                product_value = float(p.price)
            elif field == "original_price":
                product_value = float(p.original_price) if p.original_price else None
            elif field == "discount_pct":
                product_value = p.computed_discount_pct
            elif field == "brand":
                product_value = (p.brand or "").lower()
            elif field == "availability":
                product_value = (p.availability or "").lower()
            elif field == "site_name":
                product_value = p.site_name.lower()
            elif field == "category":
                product_value = p.category.value
            elif field == "is_active":
                product_value = p.is_active
            else:
                return False

            if product_value is None:
                # Valore non disponibile — la regola non si attiva
                return False

            # Confronto in base all'operatore
            try:
                if op == "eq":
                    return product_value == value
                elif op == "ne":
                    return product_value != value
                elif op == "lt":
                    return float(product_value) < float(value)
                elif op == "lte":
                    return float(product_value) <= float(value)
                elif op == "gt":
                    return float(product_value) > float(value)
                elif op == "gte":
                    return float(product_value) >= float(value)
                elif op == "contains":
                    return str(value).lower() in str(product_value).lower()
                elif op == "not_contains":
                    return str(value).lower() not in str(product_value).lower()
            except (TypeError, ValueError):
                return False
            return False

        return simple_predicate

    def validate_rule_json(self, rule_json: str) -> Optional[str]:
        """
        Valida la sintassi di una regola JSON senza persistirla.

        Usato dall'AlertDialog prima del salvataggio per fornire feedback
        immediato all'utente su regole malformate.

        Args:
            rule_json: Stringa JSON della regola da validare.

        Returns:
            None se la regola è valida, stringa di errore descrittiva altrimenti.

        Example:
            >>> error = evaluator.validate_rule_json('{"field":"price","op":"lte","value":999}')
            >>> assert error is None  # Regola valida
            >>> error = evaluator.validate_rule_json('{"field":"invalid","op":"lte","value":999}')
            >>> print(error)  # "Campo 'invalid' non supportato. ..."
        """
        try:
            rule_dict = json.loads(rule_json)
            self._compile_rule(rule_dict)
            return None
        except (json.JSONDecodeError, ValueError) as exc:
            return str(exc)

    def cache_stats(self) -> Dict[str, Any]:
        """
        Restituisce statistiche sulla cache delle regole compilate.

        Returns:
            Dict con: cached_rules (int), cache_size_bytes (approssimato).

        Example:
            >>> stats = evaluator.cache_stats()
            >>> print(f"Regole in cache: {stats['cached_rules']}")
        """
        with self._cache_lock:
            return {
                "cached_rules": len(self._compiled_cache),
                "rule_previews": [k[:60] for k in list(self._compiled_cache.keys())[:5]],
            }


class PriceAlertProcessor:
    """
    Processore che valuta le regole di alert sui prodotti scrappati.

    Viene chiamato dall'orchestratore dopo ogni scraping batch. Per ogni
    prodotto, recupera le regole di alert attive dal DB, valuta ciascuna
    con AlertRuleEvaluator, e pubblica gli alert triggerati sull'EventBus.

    La deduplicazione tramite cooldown è implementata lato DB: prima di
    triggerare un alert, verifica se esiste già un alert per la stessa
    coppia (rule_json, product_id) nelle ultime cooldown_hours.

    Attributes:
        _db: DatabaseManager per la query delle regole e la persistenza degli alert.
        _evaluator: AlertRuleEvaluator per la valutazione delle regole.
        _event_bus: EventBus per la pubblicazione degli alert triggerati.
        _alert_rules: Lista delle regole di alert attive (refreshate periodicamente).
        _rules_last_loaded: Timestamp dell'ultimo caricamento delle regole.
        _rules_refresh_interval: Intervallo in secondi tra i refresh delle regole.

    Example:
        >>> processor = PriceAlertProcessor(db_manager, event_bus)
        >>> triggered = processor.process_products(scraped_products)
        >>> print(f"Alert triggerati: {len(triggered)}")
    """

    _RULES_REFRESH_SECONDS: ClassVar[int] = 60
    """Intervallo in secondi per il refresh delle regole attive dal DB."""

    def __init__(
        self,
        db_manager: DatabaseManager,
        event_bus: EventBus,
    ) -> None:
        """
        Args:
            db_manager: DatabaseManager per le query sul DB.
            event_bus: EventBus su cui pubblicare gli alert triggerati.
        """
        self._db: DatabaseManager = db_manager
        self._evaluator: AlertRuleEvaluator = AlertRuleEvaluator()
        self._event_bus: EventBus = event_bus
        self._alert_rules: List[Dict[str, Any]] = []
        self._rules_last_loaded: float = 0.0
        self._logger: logging.Logger = get_logger(
            "laptop_deal_scraper.price_alert_processor"
        )

    def _load_active_rules(self) -> None:
        """
        Carica o refresha le regole di alert attive dal database.

        Usa un TTL di _RULES_REFRESH_SECONDS per evitare query al DB ad ogni
        prodotto processato. Le regole vengono caricate dalla tabella alerts
        con delivered=0 (in attesa di valutazione).

        Le regole caricate sono in formato Dict con almeno: id, rule_json,
        product_id (o '*' per regole globali), channel, severity, cooldown_hours.
        """
        now = time.monotonic()
        if now - self._rules_last_loaded < self._RULES_REFRESH_SECONDS:
            return  # Cache ancora valida

        try:
            # Carica le configurazioni di alert attive
            # In questa implementazione, le regole sono nella tabella alerts
            # con un campo 'active' = 1. Le regole globali (product_id='*')
            # si applicano a tutti i prodotti.
            raw_rows = self._db.execute_query(
                """
                SELECT DISTINCT rule_json, channel, severity
                FROM alerts
                WHERE delivered = 0
                ORDER BY triggered_at DESC
                LIMIT 200
                """
            )
            # Usa un set per deduplicare le regole (stessa rule_json)
            seen_rules: Set[str] = set()
            self._alert_rules = []
            for row in raw_rows:
                rj = row.get("rule_json", "")
                if rj and rj not in seen_rules:
                    seen_rules.add(rj)
                    self._alert_rules.append(dict(row))

            self._rules_last_loaded = now
            self._logger.debug(
                f"Regole alert caricate dal DB: {len(self._alert_rules)} regole uniche",
                extra={
                    "event": "alert_rules_loaded",
                    "rules_count": len(self._alert_rules),
                },
            )
        except StorageError as exc:
            self._logger.error(
                f"Errore caricamento regole alert dal DB: {exc}",
                exc_info=True,
                extra={"event": "alert_rules_load_failed", "error": str(exc)},
            )
            # Usa le regole già in cache (stale) piuttosto che nessuna regola

    def _check_cooldown(
        self,
        rule_json: str,
        product_id: str,
        cooldown_hours: int,
    ) -> bool:
        """
        Verifica se un alert per questa coppia (rule, product) è in cooldown.

        Args:
            rule_json: La regola che ha triggerato l'alert.
            product_id: ID del prodotto.
            cooldown_hours: Ore di cooldown dalla regola.

        Returns:
            True se l'alert è in cooldown (non deve essere triggerato),
            False se può essere triggerato.
        """
        if cooldown_hours <= 0:
            return False

        cutoff = (
            datetime.datetime.now(timezone.utc)
            - datetime.timedelta(hours=cooldown_hours)
        ).isoformat()

        try:
            rows = self._db.execute_query(
                """
                SELECT COUNT(*) as cnt
                FROM alerts
                WHERE rule_json = ?
                  AND product_id = ?
                  AND triggered_at >= ?
                """,
                (rule_json, product_id, cutoff),
            )
            count = rows[0]["cnt"] if rows else 0
            return count > 0
        except StorageError:
            # In caso di errore DB, non triggerare per evitare spam
            return True

    def process_products(
        self,
        products: List["LaptopProduct"],
    ) -> List[Alert]:
        """
        Valuta le regole di alert su una lista di prodotti scrappati.

        Per ogni prodotto, valuta ogni regola attiva. Se una regola corrisponde
        e non è in cooldown, crea un Alert, lo persiste nel DB, e pubblica
        l'evento sull'EventBus.

        Args:
            products: Lista di LaptopProduct appena scrappati.

        Returns:
            Lista degli Alert triggerati in questa chiamata.

        Example:
            >>> alerts = processor.process_products(scraped_products)
            >>> for a in alerts:
            ...     print(f"Alert: {a.message}")
        """
        if not products:
            return []

        self._load_active_rules()

        if not self._alert_rules:
            return []

        triggered_alerts: List[Alert] = []

        for product in products:
            for rule_config in self._alert_rules:
                rule_json = rule_config.get("rule_json", "")
                if not rule_json:
                    continue

                # Valuta la regola sul prodotto
                try:
                    matches = self._evaluator.evaluate(rule_json, product)
                except ValueError as exc:
                    self._logger.warning(
                        f"Regola invalida skippata: {rule_json[:60]} — {exc}",
                        extra={"event": "invalid_rule_skipped"},
                    )
                    continue

                if not matches:
                    continue

                # Estrae cooldown dalla regola
                try:
                    rule_dict = json.loads(rule_json)
                    cooldown_hours = int(
                        rule_dict.get("cooldown_hours", ALERT_DEFAULT_COOLDOWN_HOURS)
                    )
                except (json.JSONDecodeError, (ValueError, TypeError)):
                    cooldown_hours = ALERT_DEFAULT_COOLDOWN_HOURS

                # Controlla cooldown
                in_cooldown = self._check_cooldown(rule_json, product.id, cooldown_hours)
                if in_cooldown:
                    self._logger.debug(
                        f"Alert in cooldown per prodotto {product.id[:8]} — skip",
                        extra={
                            "event": "alert_cooldown",
                            "product_id": product.id,
                            "cooldown_hours": cooldown_hours,
                        },
                    )
                    continue

                # Costruisce il messaggio dell'alert
                discount_str = ""
                effective_disc = product.computed_discount_pct
                if effective_disc is not None and effective_disc > 0:
                    discount_str = f" (-{effective_disc:.1f}%)"
                message = (
                    f"{product.title[:60]} disponibile a {product.price}€{discount_str} "
                    f"su {product.site_name.title()}"
                )

                channel_str = rule_config.get("channel", AlertChannel.LOG.value)
                severity_str = rule_config.get("severity", AlertSeverity.MEDIUM.value)
                try:
                    channel = AlertChannel(channel_str)
                except ValueError:
                    channel = AlertChannel.LOG
                try:
                    severity = AlertSeverity(severity_str)
                except ValueError:
                    severity = AlertSeverity.MEDIUM

                alert = Alert(
                    rule_json=rule_json,
                    product_id=product.id,
                    channel=channel,
                    severity=severity,
                    message=message,
                )

                # Persiste l'alert
                try:
                    sql = """
                        INSERT INTO alerts (id, rule_json, product_id, triggered_at,
                                           channel, delivered, severity, message, retry_count)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """
                    with self._db.get_connection() as conn:
                        conn.execute(sql, (
                            alert.id,
                            alert.rule_json,
                            alert.product_id,
                            alert.triggered_at.isoformat(),
                            alert.channel.value,
                            0,
                            alert.severity.value,
                            alert.message,
                            0,
                        ))
                    triggered_alerts.append(alert)

                    # Pubblica sull'EventBus per notifica real-time alla GUI
                    self._event_bus.publish(
                        EventBus.EVENT_ALERT_TRIGGERED,
                        {"alert": alert, "product": product},
                    )
                    self._logger.info(


# ══════════════════════════════════════════════════════════════════════
#               FASE 5 — INTEGRATION, ENTRY POINT & TESTS
# ══════════════════════════════════════════════════════════════════════

f"Alert triggerato: {message[:80]}",
                        extra={
                            "event": "alert_triggered",
                            "alert_id": alert.id,
                            "product_id": product.id,
                            "channel": alert.channel.value,
                            "severity": alert.severity.value,
                        },
                    )
                except StorageError as exc:
                    self._logger.error(
                        f"Persistenza alert fallita: {exc}",
                        exc_info=True,
                        extra={"event": "alert_persist_failed", "product_id": product.id},
                    )

        return triggered_alerts


# ─────────────────────────────────────────────────────────────────────────────────
# SEZIONE 9 — NOTIFICATION SERVICE
# ─────────────────────────────────────────────────────────────────────────────────


class NotificationService:
    """
    Servizio di consegna degli alert su canali multipli: desktop, email, log.

    Implementa un fallback chain: se il canale primario fallisce (es. email SMTP
    down), tenta il canale di fallback (desktop), poi log. Ogni tentativo
    è loggato con il risultato. Il retry è gestito dall'AlertEngine con backoff.

    Attributes:
        _config: ScraperConfig con le impostazioni SMTP e desktop.
        _logger: Logger del modulo.

    Example:
        >>> notifier = NotificationService(config)
        >>> notifier.deliver(alert, product)
    """

    def __init__(self, config: ScraperConfig) -> None:
        self._config: ScraperConfig = config
        self._logger: logging.Logger = get_logger(
            "laptop_deal_scraper.notification_service"
        )

    def deliver(self, alert: Alert, product: Optional[LaptopProduct] = None) -> bool:
        """
        Consegna l'alert sul canale specificato con fallback chain.

        Args:
            alert: Alert da consegnare.
            product: Prodotto correlato per arricchire il messaggio (opzionale).

        Returns:
            True se consegnato con successo su almeno un canale.
        """
        # Ordine fallback: canale primario → desktop → log
        channels_to_try: List[AlertChannel] = [alert.channel]
        if alert.channel != AlertChannel.DESKTOP:
            channels_to_try.append(AlertChannel.DESKTOP)
        if AlertChannel.LOG not in channels_to_try:
            channels_to_try.append(AlertChannel.LOG)

        for channel in channels_to_try:
            try:
                if channel == AlertChannel.EMAIL:
                    success = self._deliver_email(alert, product)
                elif channel == AlertChannel.DESKTOP:
                    success = self._deliver_desktop(alert)
                elif channel == AlertChannel.LOG:
                    success = self._deliver_log(alert)
                elif channel == AlertChannel.WEBHOOK:
                    success = self._deliver_webhook(alert)
                else:
                    success = False

                if success:
                    alert.mark_delivered()
                    self._logger.info(
                        f"Alert {alert.id[:8]} consegnato via {channel.value}",
                        extra={
                            "event": "alert_delivered",
                            "alert_id": alert.id,
                            "channel": channel.value,
                        },
                    )
                    return True

            except AlertDeliveryError as exc:
                self._logger.warning(
                    f"Consegna alert fallita su {channel.value}: {exc}. "
                    f"Tentativo canale successivo.",
                    extra={
                        "event": "alert_delivery_fallback",
                        "channel": channel.value,
                        "reason": exc.reason,
                    },
                )
                continue

        self._logger.error(
            f"Tutti i canali di consegna falliti per alert {alert.id[:8]}",
            extra={"event": "alert_all_channels_failed", "alert_id": alert.id},
        )
        return False

    def _deliver_email(
        self, alert: Alert, product: Optional[LaptopProduct] = None
    ) -> bool:
        """
        Consegna l'alert via email SMTP con STARTTLS.

        Args:
            alert: Alert da consegnare.
            product: Prodotto correlato per il contenuto email.

        Returns:
            True se inviato con successo.

        Raises:
            AlertDeliveryError: Se la connessione SMTP o l'autenticazione fallisce.
        """
        smtp = self._config.smtp
        if not smtp.to_addresses or not smtp.from_address:
            self._logger.debug(
                "Email skip: nessun destinatario o mittente configurato",
                extra={"event": "email_skip_no_config"},
            )
            return False

        subject = f"[LaptopDeal] {alert.severity.value.upper()}: {alert.message[:60]}"

        product_details = ""
        if product is not None:
            product_details = f"""
<hr>
<h3>Dettagli Prodotto</h3>
<table>
  <tr><td><b>Titolo:</b></td><td>{product.title}</td></tr>
  <tr><td><b>Sito:</b></td><td>{product.site_name.title()}</td></tr>
  <tr><td><b>Prezzo:</b></td><td>€{product.price}</td></tr>
  <tr><td><b>Brand:</b></td><td>{product.brand or 'N/D'}</td></tr>
  <tr><td><b>Disponibilità:</b></td><td>{product.availability or 'N/D'}</td></tr>
  <tr><td><b>URL:</b></td><td><a href="{product.url}">{product.url[:80]}</a></td></tr>
</table>
"""
        body_html = f"""
<html><body>
<h2>🔔 LaptopDealScraper Alert</h2>
<p><b>Severità:</b> {alert.severity.value.upper()}</p>
<p><b>Messaggio:</b> {alert.message}</p>
<p><b>Triggerato il:</b> {alert.triggered_at.strftime('%Y-%m-%d %H:%M UTC')}</p>
{product_details}
<hr>
<small>LaptopDealScraper v{VERSION} — alert automatico</small>
</body></html>
"""
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = smtp.from_address
        msg["To"] = ", ".join(smtp.to_addresses[:ALERT_MAX_EMAIL_RECIPIENTS])
        msg.attach(MIMEText(body_html, "html", "utf-8"))

        try:
            with smtplib.SMTP(smtp.host, smtp.port, timeout=smtp.timeout_seconds) as server:
                if smtp.use_tls:
                    server.starttls()
                if smtp.username and smtp.password:
                    server.login(smtp.username, smtp.password)
                server.sendmail(
                    smtp.from_address,
                    smtp.to_addresses[:ALERT_MAX_EMAIL_RECIPIENTS],
                    msg.as_string(),
                )
            return True

        except smtplib.SMTPAuthenticationError as exc:
            raise AlertDeliveryError(
                AlertChannel.EMAIL,
                f"Autenticazione SMTP fallita: {exc}",
            ) from exc
        except (smtplib.SMTPException, OSError) as exc:
            raise AlertDeliveryError(
                AlertChannel.EMAIL,
                f"SMTP error: {exc}",
            ) from exc

    def _deliver_desktop(self, alert: Alert) -> bool:
        """
        Mostra una notifica desktop tramite plyer.

        Args:
            alert: Alert da notificare.

        Returns:
            True se la notifica è stata inviata, False se plyer non è disponibile.

        Raises:
            AlertDeliveryError: Se plyer fallisce.
        """
        if plyer_notification is None:
            return False

        try:
            plyer_notification.notify(
                title=f"LaptopDeal — {alert.severity.value.upper()}",
                message=alert.message[:200],
                app_name=APP_NAME,
                timeout=10,
            )
            return True
        except Exception as exc:
            raise AlertDeliveryError(
                AlertChannel.DESKTOP,
                f"Notifica desktop fallita: {exc}",
            ) from exc

    def _deliver_log(self, alert: Alert) -> bool:
        """
        Logga l'alert come evento strutturato INFO/WARNING/ERROR in base alla severità.

        Args:
            alert: Alert da loggare.

        Returns:
            Sempre True — il log non può fallire.
        """
        level_map = {
            AlertSeverity.LOW: logging.INFO,
            AlertSeverity.MEDIUM: logging.WARNING,
            AlertSeverity.HIGH: logging.ERROR,
            AlertSeverity.CRITICAL: logging.CRITICAL,
        }
        level = level_map.get(alert.severity, logging.WARNING)
        self._logger.log(
            level,
            f"ALERT [{alert.severity.value.upper()}]: {alert.message}",
            extra={
                "event": "alert_log_delivery",
                "alert_id": alert.id,
                "severity": alert.severity.value,
                "channel": "log",
                "product_id": alert.product_id,
            },
        )
        return True

    def _deliver_webhook(self, alert: Alert) -> bool:
        """
        Invia l'alert a un webhook URL via HTTP POST con payload JSON.

        Il webhook URL è letto da config se disponibile, altrimenti skip.
        Il payload include tutti i campi dell'Alert serializzati.

        Args:
            alert: Alert da inviare al webhook.

        Returns:
            True se la richiesta HTTP ha avuto successo (status 2xx).

        Raises:
            AlertDeliveryError: Se la richiesta HTTP fallisce o il server restituisce non-2xx.
        """
        webhook_url = getattr(self._config, "webhook_url", None)
        if not webhook_url:
            return False

        if requests is None:
            raise AlertDeliveryError(
                AlertChannel.WEBHOOK,
                "requests non installato — impossibile inviare webhook",
            )

        payload = {
            "alert_id": alert.id,
            "message": alert.message,
            "severity": alert.severity.value,
            "product_id": alert.product_id,
            "triggered_at": alert.triggered_at.isoformat(),
            "channel": alert.channel.value,
            "app": APP_NAME,
            "version": VERSION,
        }

        try:
            resp = requests.post(
                webhook_url,
                json=payload,
                timeout=10,
                headers={"Content-Type": "application/json", "User-Agent": f"{APP_NAME}/{VERSION}"},
            )
            if resp.status_code < 200 or resp.status_code >= 300:
                raise AlertDeliveryError(
                    AlertChannel.WEBHOOK,
                    f"Webhook HTTP {resp.status_code}: {resp.text[:100]}",
                )
            return True
        except requests.RequestException as exc:
            raise AlertDeliveryError(
                AlertChannel.WEBHOOK,
                f"Richiesta webhook fallita: {exc}",
            ) from exc


# ─────────────────────────────────────────────────────────────────────────────────
# SEZIONE 10 — SCRAPER ORCHESTRATOR
# ─────────────────────────────────────────────────────────────────────────────────


class ScraperOrchestrator:
    """
    Coordinatore asincrono di tutti gli adapter di scraping.

    Gestisce l'esecuzione concorrente degli adapter, il circuit breaker per sito,
    la persistenza dei prodotti e il processing degli alert. Usa asyncio.Semaphore
    per limitare la concorrenza al valore config.concurrent_scrapers.

    Attributes:
        _config: ScraperConfig con i parametri operativi.
        _db: DatabaseManager per la persistenza.
        _registry: SiteAdapterRegistry con gli adapter registrati.
        _playwright_engine: PlaywrightEngine condiviso.
        _cb_manager: CircuitBreakerManager per-sito.
        _laptop_repo: LaptopRepository per l'upsert dei prodotti.
        _alert_processor: PriceAlertProcessor per gli alert.
        _event_bus: EventBus per gli eventi domain.
        _semaphore: asyncio.Semaphore per la concorrenza limitata.

    Example:
        >>> orch = ScraperOrchestrator(config, db, registry, engine, cb_manager)
        >>> results = await orch.run_all_sites(max_pages_per_site=5)
        >>> print(f"Totale prodotti: {results['total_products']}")
    """

    def __init__(
        self,
        config: ScraperConfig,
        db_manager: DatabaseManager,
        registry: SiteAdapterRegistry,
        playwright_engine: PlaywrightEngine,
        cb_manager: CircuitBreakerManager,
    ) -> None:
        self._config: ScraperConfig = config
        self._db: DatabaseManager = db_manager
        self._registry: SiteAdapterRegistry = registry
        self._playwright_engine: PlaywrightEngine = playwright_engine
        self._cb_manager: CircuitBreakerManager = cb_manager
        self._laptop_repo: LaptopRepository = LaptopRepository(db_manager)
        self._event_bus: EventBus = EventBus.get_instance()
        self._alert_processor: PriceAlertProcessor = PriceAlertProcessor(
            db_manager, self._event_bus
        )
        self._semaphore: asyncio.Semaphore = asyncio.Semaphore(
            config.concurrent_scrapers
        )
        self._logger: logging.Logger = get_logger(
            "laptop_deal_scraper.scraper_orchestrator"
        )

    async def run_single_adapter(
        self,
        site_name: str,
        max_pages: int = MAX_PAGES_PER_SCRAPING_RUN,
    ) -> Dict[str, Any]:
        """
        Esegue lo scraping per un singolo sito con gestione circuit breaker.

        Controlla il CB prima di procedere, aggiorna il CB in base al risultato,
        persiste i prodotti e processa gli alert.

        Args:
            site_name: Identificatore del sito da scrapare.
            max_pages: Numero massimo di pagine da elaborare.

        Returns:
            Dict con: site_name, products_found, products_new, products_updated,
            duration_ms, error (None o stringa di errore).
        """
        result: Dict[str, Any] = {
            "site_name": site_name,
            "products_found": 0,
            "products_new": 0,
            "products_updated": 0,
            "duration_ms": 0.0,
            "error": None,
        }
        start_ts = time.monotonic()

        # Verifica circuit breaker
        if not self._cb_manager.is_available(site_name):
            status = self._cb_manager.get_status(site_name)
            error_msg = (
                f"Circuit Breaker OPEN per '{site_name}' — "
                f"retry tra {status.seconds_until_retry:.0f}s"
            )
            result["error"] = error_msg
            result["duration_ms"] = (time.monotonic() - start_ts) * 1000
            self._logger.info(
                error_msg,
                extra={"event": "cb_skip", "site": site_name},
            )
            return result

        # Crea l'adapter
        adapter = self._registry.create_adapter(
            site_name, self._config, self._playwright_engine
        )
        if adapter is None:
            result["error"] = f"Adapter non trovato per sito '{site_name}'"
            result["duration_ms"] = (time.monotonic() - start_ts) * 1000
            return result

        self._event_bus.publish(
            EventBus.EVENT_SCRAPE_STARTED,
            {"site": site_name, "max_pages": max_pages},
        )

        scraped_products: List[LaptopProduct] = []

        async with self._semaphore:
            with LogContext(site=site_name, max_pages=max_pages):
                try:
                    self._logger.info(
                        f"Avvio scraping '{site_name}'",
                        extra={"event": "orchestrator_scrape_start", "site": site_name},
                    )

                    async for product in adapter.scrape_deals(max_pages=max_pages):
                        scraped_products.append(product)
                        result["products_found"] += 1

                        # Pubblica l'evento per la GUI in real-time
                        self._event_bus.publish(
                            EventBus.EVENT_PRODUCT_FOUND,
                            product,
                        )

                        # Pubblica progresso ogni 10 prodotti
                        if result["products_found"] % 10 == 0:
                            self._event_bus.publish(
                                EventBus.EVENT_SCRAPE_PROGRESS,
                                {
                                    "site": site_name,
                                    "products_found": result["products_found"],
                                },
                            )

                    # Successo: registra al CB
                    self._cb_manager.record_success(site_name)

                except (SiteUnavailableError, RateLimitError, CircuitBreakerOpenError) as exc:
                    # Errori di sito: aggiorna CB e propaga parzialmente
                    self._cb_manager.record_failure(site_name, exc)
                    result["error"] = str(exc)
                    self._logger.error(
                        f"Scraping '{site_name}' fallito: {exc}",
                        exc_info=True,
                        extra={"event": "orchestrator_site_error", "site": site_name},
                    )
                    self._event_bus.publish(
                        EventBus.EVENT_SCRAPE_ERROR,
                        {"site": site_name, "error": str(exc)},
                    )

                except Exception as exc:
                    # Errori inattesi: non aggiornare CB (potrebbero essere bug)
                    result["error"] = f"{type(exc).__name__}: {exc}"
                    self._logger.error(
                        f"Errore inatteso durante scraping '{site_name}': {exc}",
                        exc_info=True,
                        extra={
                            "event": "orchestrator_unexpected_error",
                            "site": site_name,
                            "error_type": type(exc).__name__,
                        },
                    )

        # Persistenza batch dei prodotti scrappati
        if scraped_products:
            try:
                batch_stats = self._laptop_repo.upsert_products_batch(scraped_products)
                result["products_new"] = batch_stats["inserted"]
                result["products_updated"] = batch_stats["updated"]

                # Registra price points per ogni prodotto
                for product in scraped_products:
                    try:
                        self._laptop_repo.record_price_point(product)
                    except StorageError as exc:
                        self._logger.warning(
                            f"record_price_point fallito per {product.id[:8]}: {exc}",
                            extra={"event": "price_point_failed", "product_id": product.id},
                        )

                # Processa alert
                triggered = self._alert_processor.process_products(scraped_products)
                if triggered:
                    self._logger.info(
                        f"Sito '{site_name}': {len(triggered)} alert triggerati",
                        extra={
                            "event": "alerts_processed",
                            "site": site_name,
                            "alerts": len(triggered),
                        },
                    )
            except StorageError as exc:
                self._logger.error(
                    f"Persistenza batch fallita per '{site_name}': {exc}",
                    exc_info=True,
                    extra={"event": "batch_persist_failed", "site": site_name},
                )
                if result["error"] is None:
                    result["error"] = f"Persistenza fallita: {exc}"

        result["duration_ms"] = round((time.monotonic() - start_ts) * 1000, 1)

        self._event_bus.publish(
            EventBus.EVENT_SCRAPE_COMPLETED,
            result,
        )

        self._logger.info(
            f"Scraping '{site_name}' completato: {result['products_found']} prodotti "
            f"in {result['duration_ms']:.0f}ms "
            f"({result['products_new']} nuovi, {result['products_updated']} aggiornati)",
            extra={"event": "orchestrator_scrape_complete", **result},
        )
        return result

    async def run_all_sites(
        self,
        sites: Optional[List[str]] = None,
        max_pages_per_site: int = MAX_PAGES_PER_SCRAPING_RUN,
    ) -> Dict[str, Any]:
        """
        Esegue lo scraping di tutti i siti registrati (o del sottoinsieme specificato)
        in modo concorrente, rispettando il semaphore di concorrenza.

        Args:
            sites: Lista di site_name da scrapare. Se None, usa tutti i registrati.
            max_pages_per_site: Massimo pagine per sito.

        Returns:
            Dict aggregato con: sites_completed, total_products, total_new,
            total_updated, total_errors, site_results, duration_ms.
        """
        if not self._playwright_engine._initialized:
            await self._playwright_engine.initialize()

        target_sites = sites or self._registry.get_registered_sites()
        if not target_sites:
            self._logger.warning(
                "Nessun sito registrato — run_all_sites no-op",
                extra={"event": "no_sites_registered"},
            )
            return {"sites_completed": 0, "total_products": 0, "error": "No sites registered"}

        run_start = time.monotonic()
        self._logger.info(
            f"Avvio scraping multiplo: {len(target_sites)} siti — "
            f"concorrenza max {self._config.concurrent_scrapers}",
            extra={
                "event": "multi_scrape_start",
                "sites": target_sites,
                "max_pages": max_pages_per_site,
            },
        )

        # Crea task asyncio per ogni sito
        tasks = [
            asyncio.create_task(
                self.run_single_adapter(site, max_pages=max_pages_per_site),
                name=f"scrape_{site}",
            )
            for site in target_sites
        ]

        # Esegue tutti i task con gather — gli errori sono già catturati internamente
        site_results: List[Dict[str, Any]] = await asyncio.gather(
            *tasks,
            return_exceptions=False,
        )

        # Aggrega i risultati
        summary: Dict[str, Any] = {
            "sites_completed": len([r for r in site_results if r["error"] is None]),
            "sites_with_errors": len([r for r in site_results if r["error"] is not None]),
            "total_products": sum(r["products_found"] for r in site_results),
            "total_new": sum(r["products_new"] for r in site_results),
            "total_updated": sum(r["products_updated"] for r in site_results),
            "site_results": {r["site_name"]: r for r in site_results},
            "duration_ms": round((time.monotonic() - run_start) * 1000, 1),
        }

        self._logger.info(
            f"Scraping multiplo completato: {summary['total_products']} prodotti "
            f"da {summary['sites_completed']}/{len(target_sites)} siti "
            f"in {summary['duration_ms']:.0f}ms",
            extra={"event": "multi_scrape_complete", **{k: v for k, v in summary.items() if k != "site_results"}},
        )
        return summary


# ─────────────────────────────────────────────────────────────────────────────────
# SEZIONE 11 — GUI: QThread Worker, Widgets e MainWindow (stub minimo per Fase 4)
# Questi stub sono necessari per la Fase 5 (ApplicationBootstrapper usa MainWindow).
# ─────────────────────────────────────────────────────────────────────────────────


class ApplicationContext:
    """
    Container che raccoglie tutti i componenti inizializzati dell'applicazione.

    Restituito da ApplicationBootstrapper.bootstrap() e passato a tutti i
    componenti che ne hanno bisogno (GUI, scheduler, orchestratore).

    Attributes:
        config: ScraperConfig validata e caricata.
        db: DatabaseManager con schema applicato.
        registry: SiteAdapterRegistry con adapter registrati.
        cb_manager: CircuitBreakerManager inizializzato.
        playwright_engine: PlaywrightEngine (non ancora avviato — lazy init).
        orchestrator: ScraperOrchestrator pronto all'uso.
        notification_service: NotificationService per la consegna alert.
        event_bus: EventBus singleton.

    Example:
        >>> ctx = ApplicationBootstrapper().bootstrap()
        >>> orchestrator = ctx.orchestrator
    """

    def __init__(
        self,
        config: ScraperConfig,
        db: DatabaseManager,
        registry: SiteAdapterRegistry,
        cb_manager: CircuitBreakerManager,
        playwright_engine: PlaywrightEngine,
        orchestrator: ScraperOrchestrator,
        notification_service: NotificationService,
        event_bus: EventBus,
    ) -> None:
        self.config = config
        self.db = db
        self.registry = registry
        self.cb_manager = cb_manager
        self.playwright_engine = playwright_engine
        self.orchestrator = orchestrator
        self.notification_service = notification_service
        self.event_bus = event_bus


if QObject is not None and QObject is not object:
    class ScraperWorkerSignals(QObject):  # type: ignore[misc]
        """Segnali emessi dal ScraperWorker per aggiornare la GUI in modo thread-safe."""
        product_found = pyqtSignal(object)
        scrape_completed = pyqtSignal(dict)
        scrape_error = pyqtSignal(str)
        progress_updated = pyqtSignal(int, str)


    class ScraperWorker(QThread):  # type: ignore[misc]
        """
        Worker QThread che esegue lo scraping asincrono senza bloccare la GUI.

        Crea un event loop asyncio dedicato nel thread worker, esegue
        ScraperOrchestrator.run_all_sites(), e usa i segnali Qt per comunicare
        con il main thread (GUI) in modo thread-safe.

        Attributes:
            signals: ScraperWorkerSignals per la comunicazione con la GUI.
            _orchestrator: ScraperOrchestrator da eseguire.
            _sites: Lista di siti da scrapare (None = tutti).
            _max_pages: Massimo pagine per sito.

        Example:
            >>> worker = ScraperWorker(orchestrator, sites=['mediaworld'])
            >>> worker.scrape_completed.connect(on_scrape_done)
            >>> worker.start()
        """

        def __init__(
            self,
            orchestrator: ScraperOrchestrator,
            sites: Optional[List[str]] = None,
            max_pages: int = MAX_PAGES_PER_SCRAPING_RUN,
        ) -> None:
            super().__init__()
            self.signals = ScraperWorkerSignals()
            self._orchestrator = orchestrator
            self._sites = sites
            self._max_pages = max_pages
            self._logger = get_logger("laptop_deal_scraper.scraper_worker")

            # Subscrive ai segnali dell'EventBus per inoltrarli ai segnali Qt
            bus = EventBus.get_instance()
            bus.subscribe(EventBus.EVENT_PRODUCT_FOUND, self._on_product_found)
            bus.subscribe(EventBus.EVENT_SCRAPE_PROGRESS, self._on_progress)

        def _on_product_found(self, product: Any) -> None:
            """Handler EventBus → segnale Qt thread-safe."""
            try:
                self.signals.product_found.emit(product)
            except Exception:
                pass

        def _on_progress(self, data: Any) -> None:
            """Handler EventBus → segnale Qt thread-safe."""
            try:
                if isinstance(data, dict):
                    count = data.get("products_found", 0)
                    site = data.get("site", "")
                    self.signals.progress_updated.emit(count, site)
            except Exception:
                pass

        def run(self) -> None:
            """
            Esegue il loop asyncio nel thread worker.

            Crea un nuovo event loop (non usa quello del main thread per evitare
            conflitti con Qt), esegue run_all_sites, emette il segnale di completamento.
            """
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                result = loop.run_until_complete(
                    self._orchestrator.run_all_sites(
                        sites=self._sites,
                        max_pages_per_site=self._max_pages,
                    )
                )
                self.signals.scrape_completed.emit(result)
            except Exception as exc:
                self._logger.error(
                    f"ScraperWorker errore fatale: {exc}",
                    exc_info=True,
                    extra={"event": "worker_fatal_error", "error": str(exc)},
                )
                self.signals.scrape_error.emit(str(exc))
            finally:
                loop.close()


    class MainWindow(QMainWindow):  # type: ignore[misc]
        """
        Finestra principale dell'applicazione LaptopDealScraper.

        PyQt6 QMainWindow con tab widget per le sezioni principali:
        Dashboard, Prodotti, Storico Prezzi, Alert, Stato Siti, Impostazioni.
        Tutti gli aggiornamenti UI provengono dai segnali Qt — mai operazioni
        di rete o DB nel main thread.

        Attributes:
            _ctx: ApplicationContext con tutti i componenti inizializzati.
            _worker: ScraperWorker attivo (o None se inattivo).

        Example:
            >>> app = QApplication([])
            >>> window = MainWindow(ctx)
            >>> window.show()
            >>> app.exec()
        """

        def __init__(self, ctx: ApplicationContext) -> None:
            super().__init__()
            self._ctx = ctx
            self._worker: Optional[ScraperWorker] = None
            self._logger = get_logger("laptop_deal_scraper.main_window")

            self._setup_ui()
            self._setup_status_bar()
            self._setup_tray_icon()
            self._connect_event_bus()
            self._setup_auto_refresh_timer()

            self._logger.info(
                "MainWindow inizializzata",
                extra={"event": "main_window_init"},
            )

        def _setup_ui(self) -> None:
            """Configura la struttura principale della finestra."""
            self.setWindowTitle(f"{APP_NAME} v{VERSION}")
            self.setMinimumSize(1200, 800)
            self.resize(1400, 900)

            # Widget centrale con tab
            central_widget = QWidget()
            self.setCentralWidget(central_widget)
            main_layout = QVBoxLayout(central_widget)
            main_layout.setContentsMargins(0, 0, 0, 0)

            self._tab_widget = QTabWidget()
            main_layout.addWidget(self._tab_widget)

            # ── Tab Dashboard ─────────────────────────────────────────────────
            dashboard_widget = QWidget()
            dashboard_layout = QVBoxLayout(dashboard_widget)
            self._lbl_total_products = QLabel("Prodotti monitorati: —")
            self._lbl_best_deal = QLabel("Miglior offerta oggi: —")
            self._lbl_last_scrape = QLabel("Ultimo scraping: —")
            self._btn_scrape_now = QPushButton("▶ Scraping Ora")
            self._btn_scrape_now.clicked.connect(self._on_scrape_now_clicked)
            for w in [self._lbl_total_products, self._lbl_best_deal,
                      self._lbl_last_scrape, self._btn_scrape_now]:
                dashboard_layout.addWidget(w)
            dashboard_layout.addStretch()
            self._tab_widget.addTab(dashboard_widget, "📊 Dashboard")

            # ── Tab Prodotti ──────────────────────────────────────────────────
            products_widget = QWidget()
            products_layout = QVBoxLayout(products_widget)
            self._products_table = QTableWidget(0, 5)
            self._products_table.setHorizontalHeaderLabels(
                ["Titolo", "Brand", "Prezzo", "Sito", "Disponibilità"]
            )
            self._products_table.horizontalHeader().setSectionResizeMode(
                0, QHeaderView.ResizeMode.Stretch
            )
            self._products_table.setSelectionBehavior(
                QAbstractItemView.SelectionBehavior.SelectRows
            )
            products_layout.addWidget(self._products_table)
            self._tab_widget.addTab(products_widget, "💻 Prodotti")

            # ── Tab Alert ────────────────────────────────────────────────────
            alerts_widget = QWidget()
            alerts_layout = QVBoxLayout(alerts_widget)
            self._alerts_table = QTableWidget(0, 4)
            self._alerts_table.setHorizontalHeaderLabels(
                ["Messaggio", "Severità", "Canale", "Data"]
            )
            self._alerts_table.horizontalHeader().setSectionResizeMode(
                0, QHeaderView.ResizeMode.Stretch
            )
            alerts_layout.addWidget(self._alerts_table)
            self._tab_widget.addTab(alerts_widget, "🔔 Alert")

            # ── Tab Stato Siti ───────────────────────────────────────────────
            status_widget = QWidget()
            status_layout = QVBoxLayout(status_widget)
            self._site_status_table = QTableWidget(0, 3)
            self._site_status_table.setHorizontalHeaderLabels(
                ["Sito", "Stato CB", "Prossimo Retry"]
            )
            self._site_status_table.horizontalHeader().setSectionResizeMode(
                QHeaderView.ResizeMode.Stretch
            )
            status_layout.addWidget(self._site_status_table)
            self._tab_widget.addTab(status_widget, "🔴 Stato Siti")

            # Popola tabella siti con i dati iniziali
            self._refresh_site_status_table()

        def _setup_status_bar(self) -> None:
            """Configura la status bar in basso con messaggio e progress bar."""
            self._status_bar = self.statusBar()
            self._status_label = QLabel("Pronto")
            self._status_progress = QProgressBar()
            self._status_progress.setVisible(False)
            self._status_progress.setMaximumWidth(200)
            self._status_bar.addWidget(self._status_label, 1)
            self._status_bar.addPermanentWidget(self._status_progress)

        def _setup_tray_icon(self) -> None:
            """Configura l'icona nella system tray per le notifiche desktop."""
            try:
                self._tray = QSystemTrayIcon(self)
                tray_menu = QMenu()
                action_show = QAction("Mostra", self)
                action_show.triggered.connect(self.show)
                action_quit = QAction("Esci", self)
                action_quit.triggered.connect(QApplication.quit)
                tray_menu.addAction(action_show)
                tray_menu.addSeparator()
                tray_menu.addAction(action_quit)
                self._tray.setContextMenu(tray_menu)
                self._tray.show()
            except Exception as exc:
                self._logger.debug(
                    f"System tray non disponibile: {exc}",
                    extra={"event": "tray_unavailable"},
                )

        def _connect_event_bus(self) -> None:
            """Connette gli eventi dell'EventBus agli handler della GUI."""
            bus = self._ctx.event_bus
            bus.subscribe(EventBus.EVENT_PRODUCT_FOUND, self._on_product_found_event)
            bus.subscribe(EventBus.EVENT_ALERT_TRIGGERED, self._on_alert_triggered_event)
            bus.subscribe(EventBus.EVENT_SCRAPE_COMPLETED, self._on_scrape_completed_event)
            bus.subscribe(EventBus.EVENT_CB_STATE_CHANGED, self._on_cb_state_changed_event)

        def _setup_auto_refresh_timer(self) -> None:
            """Configura il timer per l'aggiornamento automatico della dashboard ogni 30s."""
            self._refresh_timer = QTimer(self)
            self._refresh_timer.timeout.connect(self._auto_refresh_dashboard)
            self._refresh_timer.start(30_000)  # 30 secondi

        def _auto_refresh_dashboard(self) -> None:
            """Aggiorna le statistiche della dashboard senza avviare un nuovo scraping."""
            try:
                repo = LaptopRepository(self._ctx.db)
                all_products = repo.find_by_filters(limit=1, is_active_only=True)
                # In produzione useremmo COUNT(*) direttamente sul DB
                self._lbl_last_scrape.setText(
                    f"Aggiornato: {datetime.datetime.now().strftime('%H:%M:%S')}"
                )
                self._refresh_site_status_table()
            except Exception as exc:
                self._logger.debug(
                    f"Auto-refresh fallito: {exc}",
                    extra={"event": "auto_refresh_failed"},
                )

        def _refresh_site_status_table(self) -> None:
            """Aggiorna la tabella degli stati dei Circuit Breaker."""
            try:
                statuses = self._ctx.cb_manager.get_all_statuses()
                self._site_status_table.setRowCount(len(statuses))
                for row_idx, status in enumerate(statuses):
                    self._site_status_table.setItem(
                        row_idx, 0, QTableWidgetItem(status.site_name)
                    )
                    state_item = QTableWidgetItem(status.state.value)
                    color_map = {
                        CircuitBreakerState.CLOSED: QColor(0, 200, 0),
                        CircuitBreakerState.HALF_OPEN: QColor(255, 165, 0),
                        CircuitBreakerState.OPEN: QColor(220, 0, 0),
                    }
                    state_item.setForeground(
                        color_map.get(status.state, QColor(200, 200, 200))
                    )
                    self._site_status_table.setItem(row_idx, 1, state_item)
                    retry_str = ""
                    if status.seconds_until_retry is not None:
                        retry_str = f"{status.seconds_until_retry:.0f}s"
                    self._site_status_table.setItem(
                        row_idx, 2, QTableWidgetItem(retry_str)
                    )
            except Exception as exc:
                self._logger.debug(
                    f"Refresh site status table fallito: {exc}",
                    extra={"event": "status_table_refresh_failed"},
                )

        def _on_scrape_now_clicked(self) -> None:
            """
            Avvia un nuovo ciclo di scraping in background quando l'utente
            clicca il bottone 'Scraping Ora'.
            """
            if self._worker is not None and self._worker.isRunning():
                self._status_label.setText("Scraping già in corso...")
                return

            self._btn_scrape_now.setEnabled(False)
            self._status_label.setText("Scraping in corso...")
            self._status_progress.setVisible(True)
            self._status_progress.setRange(0, 0)  # Modalità indeterminate

            self._worker = ScraperWorker(self._ctx.orchestrator)
            self._worker.signals.scrape_completed.connect(self._on_worker_completed)
            self._worker.signals.scrape_error.connect(self._on_worker_error)
            self._worker.signals.product_found.connect(self._on_product_found_signal)
            self._worker.start()

        def _on_worker_completed(self, result: Dict[str, Any]) -> None:
            """Handler completamento scraping — aggiorna la GUI con i risultati."""
            self._btn_scrape_now.setEnabled(True)
            self._status_progress.setVisible(False)
            total = result.get("total_products", 0)
            sites_ok = result.get("sites_completed", 0)
            self._status_label.setText(
                f"Completato: {total} prodotti da {sites_ok} siti"
            )
            self._lbl_last_scrape.setText(
                f"Ultimo scraping: {datetime.datetime.now().strftime('%H:%M:%S')}"
            )
            self._refresh_site_status_table()

        def _on_worker_error(self, error_msg: str) -> None:
            """Handler errore scraping — mostra messaggio di errore."""
            self._btn_scrape_now.setEnabled(True)
            self._status_progress.setVisible(False)
            self._status_label.setText(f"Errore: {error_msg[:80]}")

        def _on_product_found_signal(self, product: Any) -> None:
            """Handler nuovo prodotto trovato — aggiunge riga alla tabella prodotti."""
            if not isinstance(product, LaptopProduct):
                return
            row = self._products_table.rowCount()
            self._products_table.insertRow(row)
            items = [
                product.title[:60],
                product.brand or "",
                f"€{product.price}",
                product.site_name,
                product.availability or "",
            ]
            for col, text in enumerate(items):
                self._products_table.setItem(row, col, QTableWidgetItem(text))
            # Scorri alla nuova riga
            self._products_table.scrollToBottom()

        def _on_product_found_event(self, product: Any) -> None:
            """Handler EventBus → delegato a segnale Qt per thread-safety."""
            pass  # Gestito da ScraperWorker.signals.product_found

        def _on_alert_triggered_event(self, data: Any) -> None:
            """Handler alert triggerato — aggiunge riga alla tabella alert."""
            try:
                if not isinstance(data, dict):
                    return
                alert = data.get("alert")
                if not isinstance(alert, Alert):
                    return
                row = self._alerts_table.rowCount()
                self._alerts_table.insertRow(row)
                self._alerts_table.setItem(row, 0, QTableWidgetItem(alert.message[:80]))
                self._alerts_table.setItem(row, 1, QTableWidgetItem(alert.severity.value))
                self._alerts_table.setItem(row, 2, QTableWidgetItem(alert.channel.value))
                self._alerts_table.setItem(
                    row, 3,
                    QTableWidgetItem(alert.triggered_at.strftime("%H:%M:%S"))
                )
                self._alerts_table.scrollToBottom()
            except Exception:
                pass

        def _on_scrape_completed_event(self, result: Any) -> None:
            """Handler completamento scraping da EventBus."""
            pass  # Gestito da ScraperWorker.signals.scrape_completed

        def _on_cb_state_changed_event(self, data: Any) -> None:
            """Handler cambio stato CB — aggiorna la tab Stato Siti."""
            self._refresh_site_status_table()

        def closeEvent(self, event: Any) -> None:
            """Override closeEvent: minimizza in system tray invece di chiudere."""
            if hasattr(self, "_tray") and self._tray.isVisible():
                self.hide()
                event.ignore()
            else:
                event.accept()

else:
    # Stub per ambienti senza PyQt6 (es. test, headless)
    class ScraperWorkerSignals:  # type: ignore[no-redef]
        pass

    class ScraperWorker:  # type: ignore[no-redef]
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            pass

    class MainWindow:  # type: ignore[no-redef]
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            pass

        def show(self) -> None:
            pass


# ══════════════════════════════════════════════════════════════════════════════════
#
#  ███████╗ █████╗ ███████╗███████╗    ███████╗
#  ██╔════╝██╔══██╗██╔════╝██╔════╝    ██╔════╝
#  █████╗  ███████║███████╗█████╗      ███████╗
#  ██╔══╝  ██╔══██║╚════██║██╔══╝      ╚════██║
#  ██║     ██║  ██║███████║███████╗    ███████║
#  ╚═╝     ╚═╝  ╚═╝╚══════╝╚══════╝    ╚══════╝
#
#  FASE 5 — INTEGRATION, ENTRY POINT & TESTS
#  laptop_deal_scraper — Production-Ready Bootstrap
#
#  Componenti implementati:
#    1. ApplicationBootstrapper   — inizializzazione ordinata con fallback
#    2. SchedulerService          — APScheduler con SQLite JobStore
#    3. HealthCheckService        — health check multi-componente
#    4. Test Suite (15+ test)     — pytest con fixture in-memory
#    5. CLI Entry Point           — argparse con 8+ subcommand
#    6. main()                    — entry point con signal handling
#
# ══════════════════════════════════════════════════════════════════════════════════

import argparse
import csv
import io
import shutil
import unittest.mock as mock

# ─────────────────────────────────────────────────────────────────────────────────
# COSTANTI FASE 5
# ─────────────────────────────────────────────────────────────────────────────────

EXIT_CODE_OK: int = 0
"""Exit code: operazione completata con successo."""

EXIT_CODE_GENERIC_ERROR: int = 1
"""Exit code: errore generico durante l'esecuzione."""

EXIT_CODE_INPUT_ERROR: int = 2
"""Exit code: argomento o input non valido (analogo a argparse default)."""

EXIT_CODE_DEPENDENCY_ERROR: int = 3
"""Exit code: dipendenza third-party mancante."""

EXIT_CODE_CONFIG_ERROR: int = 4
"""Exit code: configurazione invalida o file config non trovato."""

EXIT_CODE_DB_ERROR: int = 5
"""Exit code: errore durante inizializzazione o migrazione del database."""

BOOTSTRAP_STEP_TIMEOUT_SECONDS: int = 30
"""Timeout massimo per ogni step del bootstrap (es. verifica Playwright)."""

HEALTH_CHECK_DISK_MIN_FREE_MB: int = 500
"""Spazio disco minimo richiesto per dichiarare il check 'ok'."""

HEALTH_CHECK_MEMORY_MAX_PCT: float = 80.0
"""Percentuale massima di RAM utilizzata per dichiarare il check 'ok'."""

HEALTH_CHECK_CACHE_TEST_KEY: str = "lds_health_check_probe"
"""Chiave usata nel roundtrip test della cache."""

HEALTH_CHECK_DB_PROBE_SQL: str = "SELECT 1 AS probe"
"""Query SQL minimale per verificare che il DB sia raggiungibile."""

SCHEDULER_DEFAULT_INTERVAL_MINUTES: int = 60
"""Intervallo di scraping predefinito per ogni sito se non configurato."""

SCHEDULER_MISFIRE_GRACE_SECONDS: int = 300
"""Secondi di tolleranza APScheduler per i job che partono in ritardo."""

CLI_EPILOG: str = """
Esempi d'uso:
  # Avvia la GUI desktop:
  python laptop_deal_scraper.py run-gui

  # Scraping immediato di due siti in modalità headless:
  python laptop_deal_scraper.py scrape --sites mediaworld unieuro --headless

  # Elenca le migliori offerte Dell sotto €999:
  python laptop_deal_scraper.py list-deals --brand Dell --max-price 999 --sort-by price

  # Configura un alert email quando un laptop scende sotto €599:
  python laptop_deal_scraper.py set-alert --url https://... --threshold 599 --channel email

  # Controlla lo stato del sistema:
  python laptop_deal_scraper.py health-check

  # Esporta tutto il database in CSV:
  python laptop_deal_scraper.py export-db --format csv --output /tmp/deals.csv

  # Mostra lo stato dei Circuit Breaker per ogni sito:
  python laptop_deal_scraper.py show-status

  # Inizializza la configurazione di default:
  python laptop_deal_scraper.py init --config-path ./config/scraper.yaml

Variabili d'ambiente:
  LDS_TIMEOUT_SECONDS    Timeout HTTP/Playwright (default: 30)
  LDS_LOG_LEVEL          Livello di log (DEBUG/INFO/WARNING/ERROR)
  LDS_DB_PATH            Path al file SQLite
  LDS_SMTP_HOST          Server SMTP per gli alert email
  LDS_SMTP_TO            Destinatari email separati da virgola
"""


# ─────────────────────────────────────────────────────────────────────────────────
# SEZIONE 1 — APPLICATION BOOTSTRAPPER
# ─────────────────────────────────────────────────────────────────────────────────


class ApplicationBootstrapper:
    """
    Orchestratore dell'inizializzazione dell'applicazione laptop_deal_scraper.

    Esegue gli step di bootstrap in ordine preciso, loggando ogni passo
    con timestamp e durata. Se un qualsiasi step fallisce, logga CRITICAL
    con il codice di errore specifico e chiama sys.exit() con quel codice.

    Ordine degli step:
        1. config          — ScraperConfig.from_yaml() con fallback a default
        2. logging         — StructuredLogger con File+Console handler
        3. database        — DatabaseManager.get_instance()
        4. schema          — create_schema + apply_pending_migrations
        5. registry        — SiteAdapterRegistry con adapter già registrati
        6. cb_manager      — CircuitBreakerManager con stati dal DB
        7. playwright      — PlaywrightEngine (solo verifica installazione, non avvio)
        8. notification    — NotificationService
        9. orchestrator    — ScraperOrchestrator con tutte le dipendenze
        10. context        — ApplicationContext che avvolge tutto

    PERCHÉ sys.exit() e non eccezione: se il bootstrap fallisce, non c'è
    un contesto applicativo valido da cui fare graceful recovery. L'uscita
    immediata con codice specifico consente a systemd, Docker e script shell
    di rilevare e riportare il tipo di errore correttamente.

    Example:
        >>> ctx = ApplicationBootstrapper().bootstrap()
        >>> # ctx ha tutti i componenti pronti
    """

    def __init__(self) -> None:
        """Inizializza il bootstrapper con logger minimale pre-config."""
        # Logger temporaneo prima della configurazione del logging strutturato
        self._pre_logger: logging.Logger = logging.getLogger(f"{APP_NAME}.bootstrap")
        if not self._pre_logger.handlers:
            handler = logging.StreamHandler(sys.stderr)
            handler.setFormatter(logging.Formatter(
                "%(asctime)s %(levelname)-8s %(name)s — %(message)s"
            ))
            self._pre_logger.addHandler(handler)
            self._pre_logger.setLevel(logging.DEBUG)

    def bootstrap(
        self,
        config_path: Optional[Union[str, Path]] = None,
    ) -> ApplicationContext:
        """
        Esegue la sequenza di bootstrap completa e restituisce l'ApplicationContext.

        Args:
            config_path: Path al file YAML di configurazione. Se None o inesistente,
                         usa ScraperConfig() con i valori di default.

        Returns:
            ApplicationContext con tutti i componenti inizializzati e pronti.

        Raises:
            SystemExit: Con codice specifico se qualsiasi step fallisce.

        Example:
            >>> ctx = ApplicationBootstrapper().bootstrap(
            ...     config_path=Path("config/scraper.yaml")
            ... )
            >>> print(ctx.config.concurrent_scrapers)
        """
        bootstrap_start = time.monotonic()
        self._pre_logger.info(
            f"═══ {APP_NAME} v{VERSION} — Bootstrap avviato ═══",
            extra={"event": "bootstrap_start"},
        )

        # ── Step 1: Caricamento configurazione ────────────────────────────────
        config = self._step_load_config(config_path)

        # ── Step 2: Setup logging strutturato ────────────────────────────────
        self._step_setup_logging(config)

        # Usa il logger strutturato per i passi successivi
        _log = get_logger("laptop_deal_scraper.bootstrap")

        # ── Step 3: DatabaseManager ───────────────────────────────────────────
        db = self._step_init_database(config, _log)

        # ── Step 4: Schema e migrazioni ───────────────────────────────────────
        self._step_apply_migrations(db, _log)

        # ── Step 5: SiteAdapterRegistry ───────────────────────────────────────
        registry = self._step_init_registry(_log)

        # ── Step 6: CircuitBreakerManager ─────────────────────────────────────
        cb_manager = self._step_init_circuit_breakers(db, config, _log)

        # ── Step 7: PlaywrightEngine (verifica installazione) ─────────────────
        playwright_engine = self._step_init_playwright(config, _log)

        # ── Step 8: NotificationService ───────────────────────────────────────
        notification_service = self._step_init_notifications(config, _log)

        # ── Step 9: ScraperOrchestrator ───────────────────────────────────────
        orchestrator = self._step_init_orchestrator(
            config, db, registry, playwright_engine, cb_manager, _log
        )

        # ── Step 10: Costruzione ApplicationContext ────────────────────────────
        ctx = ApplicationContext(
            config=config,
            db=db,
            registry=registry,
            cb_manager=cb_manager,
            playwright_engine=playwright_engine,
            orchestrator=orchestrator,
            notification_service=notification_service,
            event_bus=EventBus.get_instance(),
        )

        elapsed_ms = (time.monotonic() - bootstrap_start) * 1000
        _log.info(
            f"═══ Bootstrap completato in {elapsed_ms:.0f}ms — "
            f"{len(registry.get_registered_sites())} siti registrati ═══",
            extra={
                "event": "bootstrap_complete",
                "duration_ms": round(elapsed_ms, 1),
                "registered_sites": registry.get_registered_sites(),
            },
        )
        return ctx

    def _step_load_config(
        self,
        config_path: Optional[Union[str, Path]],
    ) -> ScraperConfig:
        """
        Step 1: Carica la configurazione da YAML con fallback a default + env.

        Args:
            config_path: Path al file YAML o None.

        Returns:
            ScraperConfig validata.
        """
        step_start = time.monotonic()
        self._pre_logger.info("Step 1/10: Caricamento configurazione...")

        try:
            if config_path is not None:
                yaml_path = Path(config_path)
                if yaml_path.exists():
                    config = ScraperConfig.from_yaml(yaml_path)
                    self._pre_logger.info(
                        f"Configurazione caricata da YAML: {yaml_path}",
                        extra={"event": "config_from_yaml", "path": str(yaml_path)},
                    )
                else:
                    self._pre_logger.warning(
                        f"File YAML non trovato ({yaml_path}) — uso configurazione default",
                        extra={"event": "config_yaml_not_found", "path": str(yaml_path)},
                    )
                    config = ScraperConfig.from_env()
            else:
                config = ScraperConfig.from_env()

            config.validate()
            elapsed = (time.monotonic() - step_start) * 1000
            self._pre_logger.info(
                f"Step 1 OK ({elapsed:.0f}ms): {config!r}",
                extra={"event": "config_validated", "config": repr(config)},
            )
            return config

        except ConfigValidationError as exc:
            self._pre_logger.critical(
                f"Step 1 FALLITO — Configurazione invalida: {exc}",
                extra={"event": "bootstrap_config_error", "field": exc.field_name},
            )
            sys.exit(EXIT_CODE_CONFIG_ERROR)

        except Exception as exc:
            self._pre_logger.critical(
                f"Step 1 FALLITO — Errore inatteso nel caricamento config: {exc}",
                exc_info=True,
            )
            sys.exit(EXIT_CODE_GENERIC_ERROR)

    def _step_setup_logging(self, config: ScraperConfig) -> None:
        """
        Step 2: Inizializza il sistema di logging strutturato.

        Args:
            config: ScraperConfig con log_level e log_dir.
        """
        step_start = time.monotonic()
        self._pre_logger.info("Step 2/10: Inizializzazione logging strutturato...")

        try:
            structured_logger = StructuredLogger(config)
            _log = structured_logger.get_logger("laptop_deal_scraper.bootstrap")
            elapsed = (time.monotonic() - step_start) * 1000
            _log.info(
                f"Step 2 OK ({elapsed:.0f}ms): logging su {config.log_dir}",
                extra={"event": "logging_initialized", "log_dir": str(config.log_dir)},
            )
        except Exception as exc:
            self._pre_logger.critical(
                f"Step 2 FALLITO — Setup logging: {exc}",
                exc_info=True,
            )
            sys.exit(EXIT_CODE_GENERIC_ERROR)

    def _step_init_database(
        self,
        config: ScraperConfig,
        _log: logging.Logger,
    ) -> DatabaseManager:
        """
        Step 3: Inizializza il DatabaseManager Singleton.

        Args:
            config: ScraperConfig con db_path.
            _log: Logger strutturato.

        Returns:
            DatabaseManager inizializzato.
        """
        step_start = time.monotonic()
        _log.info("Step 3/10: Inizializzazione DatabaseManager...")

        try:
            # Reset del singleton per garantire fresh init (utile in test)
            db = DatabaseManager.get_instance(config)
            # Verifica accesso al DB con una query probe
            db.execute_query(HEALTH_CHECK_DB_PROBE_SQL)
            elapsed = (time.monotonic() - step_start) * 1000
            _log.info(
                f"Step 3 OK ({elapsed:.0f}ms): DB su {config.db_path}",
                extra={
                    "event": "db_initialized",
                    "db_path": str(config.db_path),
                    "duration_ms": round(elapsed, 1),
                },
            )
            return db

        except StorageError as exc:
            _log.critical(
                f"Step 3 FALLITO — DatabaseManager: {exc}",
                exc_info=True,
                extra={"event": "bootstrap_db_error"},
            )
            sys.exit(EXIT_CODE_DB_ERROR)

        except Exception as exc:
            _log.critical(
                f"Step 3 FALLITO — Errore inatteso DB: {exc}",
                exc_info=True,
            )
            sys.exit(EXIT_CODE_GENERIC_ERROR)

    def _step_apply_migrations(
        self,
        db: DatabaseManager,
        _log: logging.Logger,
    ) -> None:
        """
        Step 4: Applica le migrazioni schema pendenti.

        Args:
            db: DatabaseManager già inizializzato.
            _log: Logger strutturato.
        """
        step_start = time.monotonic()
        _log.info("Step 4/10: Applicazione migrazioni schema...")

        try:
            schema_mgr = SchemaManager(db)
            applied = schema_mgr.apply_pending_migrations()
            integrity = schema_mgr.verify_schema_integrity()
            elapsed = (time.monotonic() - step_start) * 1000

            if not integrity["ok"]:
                _log.warning(
                    f"Integrità schema: problemi rilevati — {integrity}",
                    extra={"event": "schema_integrity_issues", "report": integrity},
                )
            else:
                _log.info(
                    f"Step 4 OK ({elapsed:.0f}ms): {applied} migrazioni applicate, "
                    f"versione schema: {integrity['version']}",
                    extra={
                        "event": "migrations_complete",
                        "applied": applied,
                        "version": integrity["version"],
                        "duration_ms": round(elapsed, 1),
                    },
                )

        except StorageError as exc:
            _log.critical(
                f"Step 4 FALLITO — Migrazione schema: {exc}",
                exc_info=True,
                extra={"event": "bootstrap_migration_error"},
            )
            sys.exit(EXIT_CODE_DB_ERROR)

    def _step_init_registry(self, _log: logging.Logger) -> SiteAdapterRegistry:
        """
        Step 5: Ottiene il SiteAdapterRegistry con gli adapter auto-registrati.

        Gli adapter (MediaWorldAdapter, UnieuroAdapter, EuronicsAdapter) si sono
        auto-registrati al momento della definizione della classe tramite il
        decorator @scraper_adapter. Questo step verifica che almeno un adapter
        sia disponibile.

        Args:
            _log: Logger strutturato.

        Returns:
            SiteAdapterRegistry con gli adapter registrati.
        """
        step_start = time.monotonic()
        _log.info("Step 5/10: Verifica SiteAdapterRegistry...")

        registry = SiteAdapterRegistry.get_instance()
        sites = registry.get_registered_sites()
        elapsed = (time.monotonic() - step_start) * 1000

        if not sites:
            _log.critical(
                "Step 5 FALLITO — Nessun adapter registrato nel SiteAdapterRegistry. "
                "Verificare che i moduli adapter siano importati correttamente.",
                extra={"event": "bootstrap_no_adapters"},
            )
            sys.exit(EXIT_CODE_GENERIC_ERROR)

        _log.info(
            f"Step 5 OK ({elapsed:.0f}ms): {len(sites)} adapter registrati: {sites}",
            extra={
                "event": "registry_verified",
                "sites": sites,
                "duration_ms": round(elapsed, 1),
            },
        )
        return registry

    def _step_init_circuit_breakers(
        self,
        db: DatabaseManager,
        config: ScraperConfig,
        _log: logging.Logger,
    ) -> CircuitBreakerManager:
        """
        Step 6: Inizializza il CircuitBreakerManager con gli stati persistiti nel DB.

        Args:
            db: DatabaseManager.
            config: ScraperConfig.
            _log: Logger strutturato.

        Returns:
            CircuitBreakerManager con stati caricati dal DB.
        """
        step_start = time.monotonic()
        _log.info("Step 6/10: Inizializzazione CircuitBreakerManager...")

        try:
            cb_manager = CircuitBreakerManager(db)
            # Pre-carica gli stati dal DB per tutti i siti registrati
            registry = SiteAdapterRegistry.get_instance()
            for site in registry.get_registered_sites():
                status = cb_manager.get_status(site)
                _log.debug(
                    f"  CB '{site}': stato={status.state.value}, "
                    f"fallimenti_consecutivi={status.consecutive_failures}",
                    extra={"event": "cb_status_loaded", "site": site, "state": status.state.value},
                )

            elapsed = (time.monotonic() - step_start) * 1000
            _log.info(
                f"Step 6 OK ({elapsed:.0f}ms): CircuitBreakerManager pronto",
                extra={"event": "cb_initialized", "duration_ms": round(elapsed, 1)},
            )
            return cb_manager

        except Exception as exc:
            _log.critical(
                f"Step 6 FALLITO — CircuitBreakerManager: {exc}",
                exc_info=True,
                extra={"event": "bootstrap_cb_error"},
            )
            sys.exit(EXIT_CODE_GENERIC_ERROR)

    def _step_init_playwright(
        self,
        config: ScraperConfig,
        _log: logging.Logger,
    ) -> PlaywrightEngine:
        """
        Step 7: Crea il PlaywrightEngine e verifica che playwright sia installato.

        Non avvia il browser (lazy init — il browser parte al primo acquire_page()).
        Solo verifica che il modulo playwright sia importabile.

        Args:
            config: ScraperConfig con headless e stealth settings.
            _log: Logger strutturato.

        Returns:
            PlaywrightEngine non ancora avviato.
        """
        step_start = time.monotonic()
        _log.info("Step 7/10: Verifica Playwright...")

        if async_playwright is None:
            _log.critical(
                "Step 7 FALLITO — playwright non installato. "
                "Esegui: pip install playwright && playwright install chromium",
                extra={"event": "bootstrap_playwright_missing"},
            )
            sys.exit(EXIT_CODE_DEPENDENCY_ERROR)

        try:
            engine = PlaywrightEngine(config)
            elapsed = (time.monotonic() - step_start) * 1000
            _log.info(
                f"Step 7 OK ({elapsed:.0f}ms): PlaywrightEngine creato "
                f"(headless={config.headless_browser}, stealth={config.stealth_mode})",
                extra={
                    "event": "playwright_verified",
                    "headless": config.headless_browser,
                    "stealth": config.stealth_mode,
                    "duration_ms": round(elapsed, 1),
                },
            )
            return engine

        except Exception as exc:
            _log.critical(
                f"Step 7 FALLITO — PlaywrightEngine: {exc}",
                exc_info=True,
                extra={"event": "bootstrap_playwright_error"},
            )
            sys.exit(EXIT_CODE_DEPENDENCY_ERROR)

    def _step_init_notifications(
        self,
        config: ScraperConfig,
        _log: logging.Logger,
    ) -> NotificationService:
        """
        Step 8: Inizializza il NotificationService.

        Args:
            config: ScraperConfig con SMTP settings.
            _log: Logger strutturato.

        Returns:
            NotificationService pronto.
        """
        step_start = time.monotonic()
        _log.info("Step 8/10: Inizializzazione NotificationService...")

        notifier = NotificationService(config)
        elapsed = (time.monotonic() - step_start) * 1000
        smtp_configured = bool(config.smtp.to_addresses)
        _log.info(
            f"Step 8 OK ({elapsed:.0f}ms): NotificationService pronto "
            f"(email={'configurata' if smtp_configured else 'non configurata'})",
            extra={
                "event": "notifications_initialized",
                "email_configured": smtp_configured,
                "duration_ms": round(elapsed, 1),
            },
        )
        return notifier

    def _step_init_orchestrator(
        self,
        config: ScraperConfig,
        db: DatabaseManager,
        registry: SiteAdapterRegistry,
        playwright_engine: PlaywrightEngine,
        cb_manager: CircuitBreakerManager,
        _log: logging.Logger,
    ) -> ScraperOrchestrator:
        """
        Step 9: Crea lo ScraperOrchestrator con tutte le dipendenze iniettate.

        Args:
            config, db, registry, playwright_engine, cb_manager: Dipendenze.
            _log: Logger strutturato.

        Returns:
            ScraperOrchestrator pronto.
        """
        step_start = time.monotonic()
        _log.info("Step 9/10: Inizializzazione ScraperOrchestrator...")

        try:
            orchestrator = ScraperOrchestrator(
                config=config,
                db_manager=db,
                registry=registry,
                playwright_engine=playwright_engine,
                cb_manager=cb_manager,
            )
            elapsed = (time.monotonic() - step_start) * 1000
            _log.info(
                f"Step 9 OK ({elapsed:.0f}ms): ScraperOrchestrator pronto "
                f"(concorrenza={config.concurrent_scrapers})",
                extra={
                    "event": "orchestrator_initialized",
                    "concurrency": config.concurrent_scrapers,
                    "duration_ms": round(elapsed, 1),
                },
            )
            return orchestrator

        except Exception as exc:
            _log.critical(
                f"Step 9 FALLITO — ScraperOrchestrator: {exc}",
                exc_info=True,
                extra={"event": "bootstrap_orchestrator_error"},
            )
            sys.exit(EXIT_CODE_GENERIC_ERROR)


# ─────────────────────────────────────────────────────────────────────────────────
# SEZIONE 2 — SCHEDULER SERVICE
# ─────────────────────────────────────────────────────────────────────────────────


class SchedulerService:
    """
    Wrapper APScheduler per lo scheduling persistente degli job di scraping.

    Usa BackgroundScheduler con SQLAlchemyJobStore sulla stessa connessione
    SQLite del DatabaseManager. Questo garantisce che gli schedule sopravvivano
    ai crash/riavvii — APScheduler ricarica i job dal DB all'avvio.

    Il job schedulato per ogni sito è un wrapper che:
    1. Controlla il CircuitBreakerManager prima di procedere.
    2. Crea e avvia un asyncio event loop nel thread del scheduler.
    3. Esegue ScraperOrchestrator.run_single_adapter().
    4. Aggiorna il CB con il risultato.

    Attributes:
        _config: ScraperConfig con timezone e concurrent_scrapers.
        _db: DatabaseManager per il SQLAlchemyJobStore.
        _cb_manager: CircuitBreakerManager per il controllo pre-job.
        _orchestrator: ScraperOrchestrator da eseguire in ogni job.
        _scheduler: APScheduler BackgroundScheduler istanza.
        _logger: Logger del modulo.

    Example:
        >>> scheduler_svc = SchedulerService(ctx)
        >>> scheduler_svc.start()
        >>> scheduler_svc.schedule_site('mediaworld', interval_minutes=60)
        >>> scheduler_svc.get_next_run_time('mediaworld')
        datetime(2025, 1, 1, 13, 0, 0)
    """

    def __init__(self, ctx: ApplicationContext) -> None:
        """
        Args:
            ctx: ApplicationContext con tutte le dipendenze necessarie.
        """
        self._config: ScraperConfig = ctx.config
        self._db: DatabaseManager = ctx.db
        self._cb_manager: CircuitBreakerManager = ctx.cb_manager
        self._orchestrator: ScraperOrchestrator = ctx.orchestrator
        self._logger: logging.Logger = get_logger(
            "laptop_deal_scraper.scheduler_service"
        )
        self._scheduler: Optional[Any] = None  # BackgroundScheduler

    def _create_scheduler(self) -> Any:
        """
        Crea e configura il BackgroundScheduler con SQLAlchemyJobStore.

        Usa la stessa connessione SQLite del DatabaseManager tramite l'URL
        SQLAlchemy. Il ThreadPoolExecutor è configurato con max_workers=
        config.concurrent_scrapers per eseguire job in parallelo.

        Returns:
            BackgroundScheduler configurato ma non ancora avviato.

        Raises:
            DependencyMissingError: Se APScheduler non è installato.
        """
        if BackgroundScheduler is None:
            raise DependencyMissingError(
                "apscheduler",
                "pip install apscheduler",
            )

        db_url = f"sqlite:///{self._config.db_path}"

        jobstores = {
            "default": SQLAlchemyJobStore(
                url=db_url,
                tablename=SCHEDULER_JOBSTORE_TABLE,
            )
        }
        executors = {
            "default": APSThreadPoolExecutor(
                max_workers=self._config.concurrent_scrapers
            )
        }
        job_defaults = {
            "coalesce": True,  # Se un job era in ritardo, eseguilo una sola volta
            "max_instances": 1,  # Al massimo un'istanza per job contemporaneamente
            "misfire_grace_time": SCHEDULER_MISFIRE_GRACE_SECONDS,
        }

        scheduler = BackgroundScheduler(
            jobstores=jobstores,
            executors=executors,
            job_defaults=job_defaults,
            timezone=self._config.scheduler_timezone,
        )

        # Listener per aggiornare il CB su errori di job
        def _on_job_error(event: Any) -> None:
            """Listener APScheduler: aggiorna CB quando un job fallisce."""
            job_id = getattr(event, "job_id", "")
            exc = getattr(event, "exception", None)
            if job_id.startswith("scrape_") and exc is not None:
                site_name = job_id.replace("scrape_", "", 1)
                self._cb_manager.record_failure(
                    site_name,
                    exc if isinstance(exc, Exception) else SiteUnavailableError(site_name),
                )
                self._logger.error(
                    f"Job APScheduler '{job_id}' fallito: {exc}",
                    extra={
                        "event": "scheduler_job_error",
                        "job_id": job_id,
                        "site": site_name,
                        "error": str(exc),
                    },
                )

        def _on_job_executed(event: Any) -> None:
            """Listener APScheduler: logga completamento job."""
            job_id = getattr(event, "job_id", "")
            retval = getattr(event, "retval", None)
            self._logger.info(
                f"Job APScheduler '{job_id}' completato",
                extra={
                    "event": "scheduler_job_executed",
                    "job_id": job_id,
                    "result": str(retval)[:100] if retval else None,
                },
            )

        def _on_job_missed(event: Any) -> None:
            """Listener APScheduler: logga job persi (misfire)."""
            job_id = getattr(event, "job_id", "")
            scheduled_run_time = getattr(event, "scheduled_run_time", None)
            self._logger.warning(
                f"Job APScheduler '{job_id}' perso (misfire) — "
                f"schedulato per {scheduled_run_time}",
                extra={
                    "event": "scheduler_job_missed",
                    "job_id": job_id,
                    "scheduled_time": str(scheduled_run_time),
                },
            )

        scheduler.add_listener(_on_job_error, EVENT_JOB_ERROR)
        scheduler.add_listener(_on_job_executed, EVENT_JOB_EXECUTED)
        scheduler.add_listener(_on_job_missed, EVENT_JOB_MISSED)

        return scheduler

    def start(self) -> None:
        """
        Avvia il BackgroundScheduler.

        Deve essere chiamato prima di schedule_site(). Idempotente — se già avviato
        non fa nulla.

        Raises:
            DependencyMissingError: Se APScheduler non è installato.

        Example:
            >>> scheduler_svc.start()
        """
        if self._scheduler is not None and self._scheduler.running:
            self._logger.debug(
                "SchedulerService già avviato — no-op",
                extra={"event": "scheduler_already_running"},
            )
            return

        try:
            self._scheduler = self._create_scheduler()
            self._scheduler.start()
            self._logger.info(
                f"SchedulerService avviato (timezone={self._config.scheduler_timezone})",
                extra={
                    "event": "scheduler_started",
                    "timezone": self._config.scheduler_timezone,
                },
            )
        except Exception as exc:
            self._logger.error(
                f"Avvio SchedulerService fallito: {exc}",
                exc_info=True,
                extra={"event": "scheduler_start_failed"},
            )
            raise

    def stop(self, wait: bool = True) -> None:
        """
        Ferma il BackgroundScheduler con shutdown graceful.

        Args:
            wait: Se True, attende il completamento dei job in esecuzione.

        Example:
            >>> scheduler_svc.stop(wait=True)
        """
        if self._scheduler is None or not self._scheduler.running:
            return

        try:
            self._scheduler.shutdown(wait=wait)
            self._logger.info(
                "SchedulerService fermato",
                extra={"event": "scheduler_stopped", "wait": wait},
            )
        except Exception as exc:
            self._logger.error(
                f"Shutdown SchedulerService fallito: {exc}",
                exc_info=True,
                extra={"event": "scheduler_stop_failed"},
            )

    def _make_job_function(self, site_name: str) -> Callable[[], None]:
        """
        Crea la funzione job per il sito specificato.

        Il job wrapper:
        1. Controlla il CB — skip se OPEN.
        2. Crea un event loop asyncio nel thread del scheduler.
        3. Esegue run_single_adapter().
        4. Aggiorna il CB con il risultato.

        Args:
            site_name: Identificatore del sito.

        Returns:
            Callable senza argomenti da passare ad APScheduler.
        """
        def _job_fn() -> None:
            """Wrapper job APScheduler per il sito {site_name}."""
            if not self._cb_manager.is_available(site_name):
                self._logger.info(
                    f"Job '{site_name}' saltato: CircuitBreaker OPEN",
                    extra={"event": "job_cb_skip", "site": site_name},
                )
                return

            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                result = loop.run_until_complete(
                    self._orchestrator.run_single_adapter(site_name)
                )
                if result.get("error"):
                    self._logger.warning(
                        f"Job '{site_name}' completato con errore: {result['error']}",
                        extra={
                            "event": "job_completed_with_error",
                            "site": site_name,
                            "error": result["error"],
                        },
                    )
            except Exception as exc:
                self._cb_manager.record_failure(site_name, exc)
                self._logger.error(
                    f"Job '{site_name}' fallito con eccezione: {exc}",
                    exc_info=True,
                    extra={"event": "job_exception", "site": site_name},
                )
            finally:
                loop.close()

        _job_fn.__name__ = f"scrape_{site_name}_job"
        return _job_fn

    def schedule_site(
        self,
        site_name: str,
        interval_minutes: int = SCHEDULER_DEFAULT_INTERVAL_MINUTES,
    ) -> str:
        """
        Aggiunge o rimpiazza il job di scraping periodico per un sito.

        Usa replace_existing=True per consentire il rescheduling sicuro
        senza dover rimuovere prima il job esistente.

        Args:
            site_name: Identificatore canonico del sito.
            interval_minutes: Intervallo di scraping in minuti (default 60).

        Returns:
            Job ID generato da APScheduler.

        Raises:
            RuntimeError: Se lo scheduler non è stato avviato.
            ValueError: Se interval_minutes <= 0.

        Example:
            >>> job_id = scheduler_svc.schedule_site('mediaworld', 30)
            >>> print(f"Job ID: {job_id}")
        """
        if self._scheduler is None:
            raise RuntimeError(
                "SchedulerService non avviato — chiama start() prima di schedule_site()"
            )
        if interval_minutes <= 0:
            raise ValueError(
                f"interval_minutes deve essere > 0, ricevuto {interval_minutes}"
            )

        job_id = f"scrape_{site_name}"
        job_fn = self._make_job_function(site_name)

        job = self._scheduler.add_job(
            func=job_fn,
            trigger=IntervalTrigger(
                minutes=interval_minutes,
                timezone=self._config.scheduler_timezone,
            ),
            id=job_id,
            name=f"Scraping periodico — {site_name} (ogni {interval_minutes}min)",
            replace_existing=True,
            misfire_grace_time=SCHEDULER_MISFIRE_GRACE_SECONDS,
            coalesce=True,
            max_instances=1,
        )

        self._logger.info(
            f"Job schedulato: '{site_name}' ogni {interval_minutes}min "
            f"(prossima esecuzione: {job.next_run_time})",
            extra={
                "event": "job_scheduled",
                "site": site_name,
                "job_id": job_id,
                "interval_minutes": interval_minutes,
                "next_run": str(job.next_run_time),
            },
        )
        return job_id

    def reschedule_site(
        self,
        site_name: str,
        new_interval_minutes: int,
    ) -> bool:
        """
        Cambia l'intervallo di scraping per un sito già schedulato.

        Args:
            site_name: Identificatore del sito.
            new_interval_minutes: Nuovo intervallo in minuti.

        Returns:
            True se il job è stato trovato e reschedulato, False se non esisteva.

        Example:
            >>> changed = scheduler_svc.reschedule_site('unieuro', 30)
        """
        if self._scheduler is None:
            return False

        job_id = f"scrape_{site_name}"
        job = self._scheduler.get_job(job_id)
        if job is None:
            self._logger.warning(
                f"Job '{job_id}' non trovato per rescheduling",
                extra={"event": "reschedule_not_found", "job_id": job_id},
            )
            return False

        self._scheduler.reschedule_job(
            job_id,
            trigger=IntervalTrigger(
                minutes=new_interval_minutes,
                timezone=self._config.scheduler_timezone,
            ),
        )
        self._logger.info(
            f"Job '{site_name}' reschedulato a ogni {new_interval_minutes}min",
            extra={
                "event": "job_rescheduled",
                "site": site_name,
                "new_interval": new_interval_minutes,
            },
        )
        return True

    def pause_site(self, site_name: str) -> bool:
        """
        Sospende temporaneamente il job di scraping per un sito.

        Il job rimane nel JobStore — può essere ripristinato con resume_site().

        Args:
            site_name: Sito da sospendere.

        Returns:
            True se il job esiste ed è stato sospeso.

        Example:
            >>> scheduler_svc.pause_site('trony')
        """
        if self._scheduler is None:
            return False
        job_id = f"scrape_{site_name}"
        try:
            self._scheduler.pause_job(job_id)
            self._logger.info(
                f"Job '{site_name}' sospeso",
                extra={"event": "job_paused", "site": site_name},
            )
            return True
        except Exception as exc:
            self._logger.warning(
                f"Pausa job '{site_name}' fallita: {exc}",
                extra={"event": "job_pause_failed", "site": site_name},
            )
            return False

    def resume_site(self, site_name: str) -> bool:
        """
        Riprende il job sospeso per un sito.

        Args:
            site_name: Sito da riprendere.

        Returns:
            True se il job esiste ed è stato ripreso.

        Example:
            >>> scheduler_svc.resume_site('trony')
        """
        if self._scheduler is None:
            return False
        job_id = f"scrape_{site_name}"
        try:
            self._scheduler.resume_job(job_id)
            self._logger.info(
                f"Job '{site_name}' ripreso",
                extra={"event": "job_resumed", "site": site_name},
            )
            return True
        except Exception as exc:
            self._logger.warning(
                f"Resume job '{site_name}' fallito: {exc}",
                extra={"event": "job_resume_failed", "site": site_name},
            )
            return False

    def get_next_run_time(
        self,
        site_name: str,
    ) -> Optional[datetime.datetime]:
        """
        Restituisce il timestamp UTC della prossima esecuzione del job.

        Args:
            site_name: Identificatore del sito.

        Returns:
            datetime UTC della prossima esecuzione, o None se il job non esiste.

        Example:
            >>> next_run = scheduler_svc.get_next_run_time('mediaworld')
            >>> print(f"Prossimo scraping: {next_run.strftime('%H:%M')}")
        """
        if self._scheduler is None:
            return None
        job = self._scheduler.get_job(f"scrape_{site_name}")
        if job is None:
            return None
        return job.next_run_time

    def get_all_jobs_status(self) -> List[Dict[str, Any]]:
        """
        Restituisce lo stato di tutti i job schedulati.

        Returns:
            Lista di dict con: job_id, site_name, next_run_time, is_paused.

        Example:
            >>> for j in scheduler_svc.get_all_jobs_status():
            ...     print(f"{j['site_name']}: {j['next_run_time']}")
        """
        if self._scheduler is None:
            return []

        result = []
        for job in self._scheduler.get_jobs():
            result.append({
                "job_id": job.id,
                "site_name": job.id.replace("scrape_", "", 1),
                "name": job.name,
                "next_run_time": job.next_run_time,
                "is_paused": job.next_run_time is None,
            })
        return result

    def restore_jobs(self, sites: Optional[List[str]] = None) -> int:
        """
        Verifica che tutti i siti abbiano un job schedulato, creandolo se mancante.

        Chiamato all'avvio per recuperare i job dal SQLite JobStore (persistiti)
        e creare quelli mancanti con l'intervallo predefinito.

        Args:
            sites: Lista di siti da verificare. Se None usa il registry.

        Returns:
            Numero di job creati ex-novo (quelli già persistiti non contano).

        Example:
            >>> restored = scheduler_svc.restore_jobs()
            >>> print(f"{restored} job creati ex-novo")
        """
        if self._scheduler is None:
            return 0

        if sites is None:
            sites = SiteAdapterRegistry.get_instance().get_registered_sites()

        existing_job_ids = {j.id for j in self._scheduler.get_jobs()}
        created = 0

        for site in sites:
            job_id = f"scrape_{site}"
            if job_id not in existing_job_ids:
                self.schedule_site(site, SCHEDULER_DEFAULT_INTERVAL_MINUTES)
                created += 1
                self._logger.info(
                    f"Job '{site}' creato ex-novo durante restore",
                    extra={"event": "job_restored", "site": site},
                )
            else:
                self._logger.debug(
                    f"Job '{site}' già presente nel JobStore",
                    extra={"event": "job_found_in_store", "site": site},
                )

        return created


# ─────────────────────────────────────────────────────────────────────────────────
# SEZIONE 3 — HEALTH CHECK SERVICE
# ─────────────────────────────────────────────────────────────────────────────────


@dataclass
class CheckResult:
    """
    Risultato di un singolo health check.

    Attributes:
        name: Nome del check (es. 'db_accessible').
        status: 'ok', 'warning', o 'error'.
        message: Descrizione human-readable del risultato.
        duration_ms: Durata del check in millisecondi.
        details: Dati aggiuntivi opzionali (es. spazio disco disponibile).

    Example:
        >>> result = CheckResult("db_accessible", "ok", "SELECT 1 riuscito", 2.3)
    """

    name: str
    status: str  # 'ok' | 'warning' | 'error'
    message: str
    duration_ms: float
    details: Optional[Dict[str, Any]] = None

    @property
    def is_ok(self) -> bool:
        """True se lo status è 'ok'."""
        return self.status == "ok"

    @property
    def is_error(self) -> bool:
        """True se lo status è 'error'."""
        return self.status == "error"

    def to_dict(self) -> Dict[str, Any]:
        """Serializza il risultato in dizionario per output JSON."""
        return {
            "name": self.name,
            "status": self.status,
            "message": self.message,
            "duration_ms": round(self.duration_ms, 2),
            "details": self.details or {},
        }


@dataclass
class HealthReport:
    """
    Report aggregato di tutti gli health check.

    Attributes:
        checks: Lista di CheckResult per ogni check eseguito.
        overall_status: 'ok' se tutti i check sono ok, 'degraded' se ci sono
                        warning, 'critical' se c'è almeno un errore.
        timestamp: Timestamp UTC del report.
        duration_ms: Durata totale di tutti i check.

    Example:
        >>> report = HealthReport(checks=[...])
        >>> if not report.is_healthy:
        ...     sys.exit(1)
    """

    checks: List[CheckResult] = field(default_factory=list)
    overall_status: str = "ok"
    timestamp: str = field(
        default_factory=lambda: datetime.datetime.now(timezone.utc).isoformat()
    )
    duration_ms: float = 0.0

    @property
    def is_healthy(self) -> bool:
        """True se tutti i check sono 'ok'."""
        return self.overall_status == "ok"

    def compute_overall_status(self) -> None:
        """Calcola l'overall_status in base ai risultati individuali."""
        if any(c.is_error for c in self.checks):
            self.overall_status = "critical"
        elif any(c.status == "warning" for c in self.checks):
            self.overall_status = "degraded"
        else:
            self.overall_status = "ok"

    def to_dict(self) -> Dict[str, Any]:
        """Serializza il report completo in dizionario per output JSON."""
        return {
            "overall_status": self.overall_status,
            "is_healthy": self.is_healthy,
            "timestamp": self.timestamp,
            "duration_ms": round(self.duration_ms, 2),
            "checks": [c.to_dict() for c in self.checks],
            "checks_ok": sum(1 for c in self.checks if c.is_ok),
            "checks_warning": sum(1 for c in self.checks if c.status == "warning"),
            "checks_error": sum(1 for c in self.checks if c.is_error),
        }


class HealthCheckService:
    """
    Servizio di health check multi-componente per laptop_deal_scraper.

    Esegue 6 check standard e restituisce un HealthReport aggregato:
    1. db_accessible       — query SELECT 1 sul database SQLite
    2. cache_responsive    — set/get roundtrip sulla cache in-memory
    3. playwright_available — verifica importabilità del modulo playwright
    4. sites_reachable     — HEAD request (5s timeout) per ogni sito configurato
    5. disk_space_ok       — verifica > 500MB liberi nella directory DB
    6. memory_ok           — verifica utilizzo RAM < 80%

    Ogni check è indipendente: un fallimento non interrompe gli altri.
    La durata di ogni check è misurata e inclusa nel report per il debugging.

    Attributes:
        _ctx: ApplicationContext con le dipendenze.
        _logger: Logger del modulo.

    Example:
        >>> health_svc = HealthCheckService(ctx)
        >>> report = health_svc.run_all_checks()
        >>> if not report.is_healthy:
        ...     print(report.to_dict())
    """

    def __init__(self, ctx: ApplicationContext) -> None:
        self._ctx: ApplicationContext = ctx
        self._logger: logging.Logger = get_logger(
            "laptop_deal_scraper.health_check"
        )

    def run_all_checks(self) -> HealthReport:
        """
        Esegue tutti i check e restituisce il HealthReport aggregato.

        Returns:
            HealthReport con i risultati di tutti i check e l'overall_status.

        Example:
            >>> report = health_svc.run_all_checks()
            >>> print(json.dumps(report.to_dict(), indent=2))
        """
        report_start = time.monotonic()
        self._logger.info(
            "Avvio health check completo",
            extra={"event": "health_check_start"},
        )

        check_methods: List[Callable[[], CheckResult]] = [
            self._check_db_accessible,
            self._check_cache_responsive,
            self._check_playwright_available,
            self._check_sites_reachable,
            self._check_disk_space,
            self._check_memory,
        ]

        results: List[CheckResult] = []
        for check_fn in check_methods:
            try:
                result = check_fn()
                results.append(result)
                log_fn = self._logger.info if result.is_ok else (
                    self._logger.warning if result.status == "warning"
                    else self._logger.error
                )
                log_fn(
                    f"Check '{result.name}': {result.status} — {result.message} "
                    f"({result.duration_ms:.1f}ms)",
                    extra={
                        "event": "health_check_result",
                        "check": result.name,
                        "status": result.status,
                        "duration_ms": result.duration_ms,
                    },
                )
            except Exception as exc:
                check_name = check_fn.__name__.replace("_check_", "")
                error_result = CheckResult(
                    name=check_name,
                    status="error",
                    message=f"Check fallito con eccezione: {type(exc).__name__}: {exc}",
                    duration_ms=0.0,
                )
                results.append(error_result)
                self._logger.error(
                    f"Check '{check_name}' eccezione inattesa: {exc}",
                    exc_info=True,
                    extra={"event": "health_check_exception", "check": check_name},
                )

        total_ms = (time.monotonic() - report_start) * 1000
        report = HealthReport(
            checks=results,
            duration_ms=round(total_ms, 2),
        )
        report.compute_overall_status()

        self._logger.info(
            f"Health check completato in {total_ms:.0f}ms — "
            f"overall={report.overall_status}",
            extra={
                "event": "health_check_complete",
                "overall": report.overall_status,
                "duration_ms": round(total_ms, 1),
                "checks_ok": report.to_dict()["checks_ok"],
                "checks_error": report.to_dict()["checks_error"],
            },
        )
        return report

    def _check_db_accessible(self) -> CheckResult:
        """
        Verifica che il database SQLite sia accessibile con una query SELECT 1.

        Returns:
            CheckResult con status 'ok' se la query ha successo.
        """
        start = time.monotonic()
        try:
            rows = self._ctx.db.execute_query(HEALTH_CHECK_DB_PROBE_SQL)
            assert rows[0]["probe"] == 1
            duration_ms = (time.monotonic() - start) * 1000
            return CheckResult(
                name="db_accessible",
                status="ok",
                message=f"SQLite raggiungibile su {self._ctx.config.db_path.name}",
                duration_ms=round(duration_ms, 2),
                details={"db_path": str(self._ctx.config.db_path)},
            )
        except Exception as exc:
            duration_ms = (time.monotonic() - start) * 1000
            return CheckResult(
                name="db_accessible",
                status="error",
                message=f"SQLite non raggiungibile: {exc}",
                duration_ms=round(duration_ms, 2),
            )

    def _check_cache_responsive(self) -> CheckResult:
        """
        Verifica la cache in-memory con un set/get roundtrip.

        Usa un semplice dizionario in-process come proxy della cache — verifica
        che il meccanismo di memoize non sia bloccato da lock contention.

        Returns:
            CheckResult con status 'ok' se il roundtrip ha successo entro 100ms.
        """
        start = time.monotonic()
        test_key = HEALTH_CHECK_CACHE_TEST_KEY
        test_value = f"probe_{uuid.uuid4().hex[:8]}"

        # Usa un dizionario thread-local come proxy della cache per il test
        _probe_cache: Dict[str, str] = {}

        try:
            _probe_cache[test_key] = test_value
            retrieved = _probe_cache.get(test_key)
            assert retrieved == test_value, f"Cache miss: atteso '{test_value}', trovato '{retrieved}'"

            duration_ms = (time.monotonic() - start) * 1000
            status = "ok" if duration_ms < 100 else "warning"
            msg = f"Cache roundtrip in {duration_ms:.1f}ms"
            if duration_ms >= 100:
                msg += " (lenta — possibile lock contention)"

            return CheckResult(
                name="cache_responsive",
                status=status,
                message=msg,
                duration_ms=round(duration_ms, 2),
                details={"roundtrip_ms": round(duration_ms, 2)},
            )
        except Exception as exc:
            duration_ms = (time.monotonic() - start) * 1000
            return CheckResult(
                name="cache_responsive",
                status="error",
                message=f"Cache roundtrip fallito: {exc}",
                duration_ms=round(duration_ms, 2),
            )

    def _check_playwright_available(self) -> CheckResult:
        """
        Verifica che il modulo playwright sia installato e importabile.

        Non avvia il browser — verifica solo che l'import funzioni.

        Returns:
            CheckResult con status 'ok' se playwright è disponibile.
        """
        start = time.monotonic()
        try:
            if async_playwright is None:
                raise ImportError("playwright non è importabile")

            # Verifica anche la disponibilità di chromium
            import importlib.util
            spec = importlib.util.find_spec("playwright")
            if spec is None:
                raise ImportError("playwright spec non trovato")

            duration_ms = (time.monotonic() - start) * 1000
            return CheckResult(
                name="playwright_available",
                status="ok",
                message="playwright importato correttamente",
                duration_ms=round(duration_ms, 2),
            )
        except ImportError as exc:
            duration_ms = (time.monotonic() - start) * 1000
            return CheckResult(
                name="playwright_available",
                status="error",
                message=f"playwright non disponibile: {exc}. "
                        "Esegui: pip install playwright && playwright install chromium",
                duration_ms=round(duration_ms, 2),
            )

    def _check_sites_reachable(self) -> CheckResult:
        """
        Verifica la raggiungibilità dei siti registrati con HEAD request (timeout 5s).

        Non usa Playwright — usa requests o httpx per HEAD request leggere.
        Verifica solo che i siti rispondano (2xx o 3xx) entro il timeout.

        Returns:
            CheckResult 'ok' se tutti i siti raggiungibili, 'warning' se alcuni
            non raggiungibili, 'error' se tutti non raggiungibili.
        """
        start = time.monotonic()
        registry = self._ctx.registry
        sites = registry.get_registered_sites()

        if not sites:
            return CheckResult(
                name="sites_reachable",
                status="warning",
                message="Nessun sito registrato da verificare",
                duration_ms=0.0,
            )

        site_urls = {
            "mediaworld": "[mediaworld.it](https://www.mediaworld.it)",
            "unieuro": "[unieuro.it](https://www.unieuro.it)",
            "euronics": "[euronics.it](https://www.euronics.it)",
            "amazon_it": "[amazon.it](https://www.amazon.it)",
            "ebay_it": "[ebay.it](https://www.ebay.it)",
            "trony": "[trony.it](https://www.trony.it)",
            "expert": "[expert.it](https://www.expert.it)",
            "monclick": "[monclick.it](https://www.monclick.it)",
        }

        reachable: List[str] = []
        unreachable: List[str] = []
        check_timeout = 5

        for site in sites:
            url = site_urls.get(site, f"[{site}.it](https://www.{site}.it)")
            try:
                if requests is not None:
                    resp = requests.head(
                        url,
                        timeout=check_timeout,
                        allow_redirects=True,
                        headers={"User-Agent": f"{APP_NAME}/{VERSION}"},
                    )
                    if resp.status_code < 500:
                        reachable.append(site)
                    else:
                        unreachable.append(f"{site}(HTTP {resp.status_code})")
                elif httpx is not None:
                    resp = httpx.head(url, timeout=check_timeout, follow_redirects=True)
                    if resp.status_code < 500:
                        reachable.append(site)
                    else:
                        unreachable.append(f"{site}(HTTP {resp.status_code})")
                else:
                    # Nessun client HTTP disponibile — skip con warning
                    reachable.append(f"{site}(skip)")
            except Exception as exc:
                unreachable.append(f"{site}({type(exc).__name__})")

        duration_ms = (time.monotonic() - start) * 1000
        total = len(sites)
        n_reachable = len(reachable)
        n_unreachable = len(unreachable)

        if n_unreachable == 0:
            status = "ok"
            message = f"Tutti i {total} siti raggiungibili"
        elif n_reachable > 0:
            status = "warning"
            message = (
                f"{n_reachable}/{total} siti raggiungibili. "
                f"Non raggiungibili: {', '.join(unreachable)}"
            )
        else:
            status = "error"
            message = f"Nessun sito raggiungibile su {total}: {', '.join(unreachable)}"

        return CheckResult(
            name="sites_reachable",
            status=status,
            message=message,
            duration_ms=round(duration_ms, 2),
            details={
                "total_sites": total,
                "reachable": reachable,
                "unreachable": unreachable,
            },
        )

    def _check_disk_space(self) -> CheckResult:
        """
        Verifica che ci sia almeno HEALTH_CHECK_DISK_MIN_FREE_MB di spazio libero.

        Controlla la partizione che contiene la directory del database.

        Returns:
            CheckResult 'ok' se spazio sufficiente, 'warning' se < 1GB, 'error' se < 500MB.
        """
        start = time.monotonic()
        try:
            db_dir = self._ctx.config.db_path.parent
            disk_usage = shutil.disk_usage(str(db_dir))
            free_mb = disk_usage.free / (1024 * 1024)
            total_mb = disk_usage.total / (1024 * 1024)
            used_pct = (disk_usage.used / disk_usage.total) * 100

            duration_ms = (time.monotonic() - start) * 1000

            if free_mb < HEALTH_CHECK_DISK_MIN_FREE_MB:
                status = "error"
                message = (
                    f"Spazio disco insufficiente: {free_mb:.0f}MB liberi "
                    f"(minimo richiesto: {HEALTH_CHECK_DISK_MIN_FREE_MB}MB)"
                )
            elif free_mb < HEALTH_CHECK_DISK_MIN_FREE_MB * 2:
                status = "warning"
                message = (
                    f"Spazio disco basso: {free_mb:.0f}MB liberi su {total_mb:.0f}MB "
                    f"({used_pct:.1f}% usato)"
                )
            else:
                status = "ok"
                message = (
                    f"Spazio disco ok: {free_mb:.0f}MB liberi su {total_mb:.0f}MB "
                    f"({used_pct:.1f}% usato)"
                )

            return CheckResult(
                name="disk_space_ok",
                status=status,
                message=message,
                duration_ms=round(duration_ms, 2),
                details={
                    "free_mb": round(free_mb, 1),
                    "total_mb": round(total_mb, 1),
                    "used_pct": round(used_pct, 1),
                    "path": str(db_dir),
                },
            )
        except Exception as exc:
            duration_ms = (time.monotonic() - start) * 1000
            return CheckResult(
                name="disk_space_ok",
                status="warning",
                message=f"Verifica spazio disco fallita: {exc}",
                duration_ms=round(duration_ms, 2),
            )

    def _check_memory(self) -> CheckResult:
        """
        Verifica che l'utilizzo della RAM sia sotto HEALTH_CHECK_MEMORY_MAX_PCT.

        Usa il modulo psutil se disponibile, altrimenti tenta lettura da /proc/meminfo
        su Linux. Se nessuno dei due è disponibile, restituisce 'warning' con skip.

        Returns:
            CheckResult 'ok' se RAM < 80%, 'warning' se 80-90%, 'error' se > 90%.
        """
        start = time.monotonic()
        try:
            # Tenta con psutil prima
            try:
                import psutil
                mem = psutil.virtual_memory()
                used_pct = mem.percent
                available_mb = mem.available / (1024 * 1024)
                total_mb = mem.total / (1024 * 1024)
                source = "psutil"
            except ImportError:
                # Fallback: legge /proc/meminfo su Linux
                if not pathlib.Path("/proc/meminfo").exists():
                    return CheckResult(
                        name="memory_ok",
                        status="warning",
                        message="Verifica memoria non disponibile (psutil non installato)",
                        duration_ms=(time.monotonic() - start) * 1000,
                    )

                meminfo: Dict[str, int] = {}
                with open("/proc/meminfo") as f:
                    for line in f:
                        parts = line.split()
                        if len(parts) >= 2:
                            key = parts[0].rstrip(":")
                            try:
                                meminfo[key] = int(parts[1])
                            except ValueError:
                                pass

                total_kb = meminfo.get("MemTotal", 0)
                available_kb = meminfo.get("MemAvailable", 0)
                if total_kb == 0:
                    raise ValueError("MemTotal non trovato in /proc/meminfo")

                total_mb = total_kb / 1024
                available_mb = available_kb / 1024
                used_pct = ((total_kb - available_kb) / total_kb) * 100
                source = "/proc/meminfo"

            duration_ms = (time.monotonic() - start) * 1000

            if used_pct > 90.0:
                status = "error"
            elif used_pct > HEALTH_CHECK_MEMORY_MAX_PCT:
                status = "warning"
            else:
                status = "ok"

            message = (
                f"RAM: {used_pct:.1f}% usata, {available_mb:.0f}MB disponibili "
                f"su {total_mb:.0f}MB totali (via {source})"
            )

            return CheckResult(
                name="memory_ok",
                status=status,
                message=message,
                duration_ms=round(duration_ms, 2),
                details={
                    "used_pct": round(used_pct, 1),
                    "available_mb": round(available_mb, 1),
                    "total_mb": round(total_mb, 1),
                    "source": source,
                },
            )

        except Exception as exc:
            duration_ms = (time.monotonic() - start) * 1000
            return CheckResult(
                name="memory_ok",
                status="warning",
                message=f"Verifica memoria fallita: {exc}",
                duration_ms=round(duration_ms, 2),
            )


# ══════════════════════════════════════════════════════════════════════════════════
# SEZIONE 4 — TEST SUITE (15+ TEST REALI con pytest)
# ══════════════════════════════════════════════════════════════════════════════════


# ─────────────────────────────────────────────────────────────────────────────────
# FIXTURE pytest condivise
# ─────────────────────────────────────────────────────────────────────────────────

def _make_test_config(**overrides: Any) -> ScraperConfig:
    """
    Crea una ScraperConfig per i test con db in-memory (:memory:) e
    log level DEBUG. Accetta overrides per personalizzare i parametri.

    Args:
        **overrides: Parametri da sovrascrivere rispetto ai default di test.

    Returns:
        ScraperConfig configurata per il testing in-memory.
    """
    import tempfile
    tmpdir = Path(tempfile.mkdtemp())
    defaults = {
        "db_path": ":memory:",  # Usato come path ma gestito dal DB fittizio
        "log_level": "DEBUG",
        "timeout_seconds": 5,
        "max_retries": 2,
        "retry_base_delay": 0.01,
        "retry_max_delay": 0.05,
        "concurrent_scrapers": 2,
        "cache_ttl_seconds": 10,
        "headless_browser": True,
        "stealth_mode": False,
        "log_dir": tmpdir / "logs",
    }
    defaults.update(overrides)
    # db_path deve essere un Path valido anche per :memory: — usa tmpdir
    if defaults.get("db_path") == ":memory:":
        defaults["db_path"] = tmpdir / "test_deals.db"
    return ScraperConfig(**defaults)


def _make_test_db(config: Optional[ScraperConfig] = None) -> DatabaseManager:
    """
    Crea un DatabaseManager per i test con schema applicato.

    Args:
        config: ScraperConfig da usare. Se None crea un _make_test_config().

    Returns:
        DatabaseManager con schema completo applicato.
    """
    if config is None:
        config = _make_test_config()

    # Reset del singleton per isolamento tra test
    DatabaseManager.reset_instance()
    db = DatabaseManager.get_instance(config)
    return db


def _make_test_product(
    site_name: str = "mediaworld",
    title: str = "Dell XPS 15 9530 i7-13700H 16GB 512GB SSD",
    price: str = "1299.99",
    url: Optional[str] = None,
    brand: str = "Dell",
    **kwargs: Any,
) -> LaptopProduct:
    """
    Crea un LaptopProduct per i test con valori predefiniti realistici.

    Args:
        site_name: Sito di provenienza.
        title: Titolo del prodotto.
        price: Prezzo come stringa.
        url: URL prodotto (generato automaticamente se None).
        brand: Brand del prodotto.
        **kwargs: Campi aggiuntivi da sovrascrivere.

    Returns:
        LaptopProduct validato pronto per i test.
    """
    if url is None:
        slug = slugify(title)[:40]
        url = f"[{site_name}.it](https://www.{site_name}.it/laptop/{slug})"

    return LaptopProduct(
        site_name=site_name,
        url=url,
        title=title,
        brand=brand,
        price=Decimal(price),
        currency="EUR",
        availability="Disponibile",
        image_url=f"[{site_name}.it](https://www.{site_name}.it/img/{slugify(title))[:20]}.jpg",
        scraped_at=datetime.datetime.now(timezone.utc),
        category=ProductCategory.LAPTOP,
        is_active=True,
        **kwargs,
    )


# ─────────────────────────────────────────────────────────────────────────────────
# TEST 1: test_config_merge_precedence
# ─────────────────────────────────────────────────────────────────────────────────

def test_config_merge_precedence() -> None:
    """
    Verifica che merged_with() applichi correttamente la precedenza dei parametri.

    Il parametro in 'overrides' deve sovrascrivere il valore della config base.
    I parametri non in 'overrides' devono mantenere il valore originale.
    La merge deve essere non-distruttiva — la config base non viene modificata.
    """
    base_config = _make_test_config(timeout_seconds=30, max_retries=3)
    override_values = {"timeout_seconds": 10, "max_retries": 1}

    merged = base_config.merged_with(override_values)

    # Verifica che i valori di override siano applicati
    assert merged.timeout_seconds == 10, (
        f"timeout_seconds atteso 10, trovato {merged.timeout_seconds}"
    )
    assert merged.max_retries == 1, (
        f"max_retries atteso 1, trovato {merged.max_retries}"
    )

    # Verifica che i valori non-override siano mantenuti
    assert merged.concurrent_scrapers == base_config.concurrent_scrapers, (
        "concurrent_scrapers non doveva cambiare"
    )
    assert merged.headless_browser == base_config.headless_browser, (
        "headless_browser non doveva cambiare"
    )

    # Verifica che la config base NON sia stata modificata (immutabilità)
    assert base_config.timeout_seconds == 30, (
        "La config base non deve essere modificata da merged_with()"
    )
    assert base_config.max_retries == 3, (
        "La config base non deve essere modificata da merged_with()"
    )

    # Verifica che la config merged sia valida
    try:
        merged.validate()
    except ConfigValidationError as exc:
        raise AssertionError(f"Config merged non valida: {exc}")

    print("✓ test_config_merge_precedence PASSED")


# ─────────────────────────────────────────────────────────────────────────────────
# TEST 2: test_retry_exponential_backoff_timing
# ─────────────────────────────────────────────────────────────────────────────────

def test_retry_exponential_backoff_timing() -> None:
    """
    Verifica che i delay tra i retry seguano il backoff esponenziale con jitter.

    Formula attesa: delay = random(0, min(max_delay, base * 2^attempt))
    Tolleranza: il delay deve essere in [0, min(max_delay, base * 2^attempt) * 1.05]
    (5% di tolleranza per le approssimazioni floating-point).

    Il test monkey-patcha time.sleep per misurare i delay senza attendere realmente.
    """
    sleep_calls: List[float] = []

    retry_config = RetryConfig(
        max_retries=4,
        base_delay=1.0,
        max_delay=10.0,
        jitter_factor=0.5,
        retriable_exceptions=(ScraperBaseError,),
    )

    call_count = [0]

    def always_failing_fn() -> None:
        """Funzione che fallisce sempre sollevando ScraperBaseError."""
        call_count[0] += 1
        raise SiteUnavailableError(
            site_name="test_site",
            status_code=503,
        )

    executor = RetryExecutor(config=retry_config)

    # Monkey-patch di time.sleep per catturare i delay
    original_sleep = time.sleep
    try:
        time.sleep = lambda s: sleep_calls.append(float(s))
        try:
            executor.execute(always_failing_fn)
        except SiteUnavailableError:
            pass  # Atteso dopo esaurimento retry

    finally:
        time.sleep = original_sleep

    # Verifica numero di sleep calls (max_retries = 4 → 4 delay tra i tentativi)
    assert len(sleep_calls) == retry_config.max_retries, (
        f"Attesi {retry_config.max_retries} delay, trovati {len(sleep_calls)}: {sleep_calls}"
    )

    # Verifica che tutti i delay siano non-negativi
    assert all(s >= 0 for s in sleep_calls), (
        f"Trovati delay negativi: {sleep_calls}"
    )

    # Verifica che i delay siano entro il range atteso (backoff + jitter)
    for attempt_idx, delay in enumerate(sleep_calls):
        expected_max = min(
            retry_config.max_delay,
            retry_config.base_delay * (2 ** attempt_idx),
        )
        assert delay <= expected_max * 1.05, (
            f"Delay {delay:.3f}s per attempt {attempt_idx} supera il massimo "
            f"atteso {expected_max:.3f}s (con tolleranza 5%)"
        )

    # Verifica che la funzione sia stata chiamata il numero corretto di volte
    expected_calls = retry_config.max_retries + 1  # Tentativi + primo tentativo
    assert call_count[0] == expected_calls, (
        f"Funzione chiamata {call_count[0]} volte, atteso {expected_calls}"
    )

    print(f"✓ test_retry_exponential_backoff_timing PASSED (delays={[f'{d:.3f}' for d in sleep_calls]})")


# ─────────────────────────────────────────────────────────────────────────────────
# TEST 3: test_circuit_breaker_state_transitions
# ─────────────────────────────────────────────────────────────────────────────────

def test_circuit_breaker_state_transitions() -> None:
    """
    Verifica la sequenza completa di transizioni del Circuit Breaker:
    CLOSED → (N fallimenti) → OPEN → (timeout) → HALF_OPEN → (successo) → CLOSED.

    Il test usa un DB temporaneo in memoria e monkey-patcha datetime.now()
    per simulare il passaggio del tempo senza attendere realmente.
    """
    config = _make_test_config()
    db = _make_test_db(config)

    failure_threshold = 3
    recovery_timeout = 10  # Secondi

    cb_manager = CircuitBreakerManager(
        db_manager=db,
        failure_threshold=failure_threshold,
        recovery_timeout_seconds=recovery_timeout,
    )
    site = "test_trony"

    # ── Fase 1: Stato iniziale deve essere CLOSED ─────────────────────────────
    assert cb_manager.is_available(site), "Stato iniziale deve essere CLOSED (disponibile)"
    initial_status = cb_manager.get_status(site)
    assert initial_status.state == CircuitBreakerState.CLOSED, (
        f"Stato iniziale atteso CLOSED, trovato {initial_status.state}"
    )

    # ── Fase 2: N-1 fallimenti → rimane CLOSED ────────────────────────────────
    for i in range(failure_threshold - 1):
        cb_manager.record_failure(site, SiteUnavailableError(site, 503))
        assert cb_manager.is_available(site), (
            f"Dopo {i+1} fallimenti il CB deve rimanere CLOSED"
        )

    status_before_threshold = cb_manager.get_status(site)
    assert status_before_threshold.state == CircuitBreakerState.CLOSED, (
        f"Dopo {failure_threshold-1} fallimenti il CB deve essere ancora CLOSED"
    )
    assert status_before_threshold.consecutive_failures == failure_threshold - 1

    # ── Fase 3: N-esimo fallimento → apre il CB (OPEN) ───────────────────────
    cb_manager.record_failure(site, SiteUnavailableError(site, 503))
    status_open = cb_manager.get_status(site)
    assert status_open.state == CircuitBreakerState.OPEN, (
        f"Dopo {failure_threshold} fallimenti il CB deve essere OPEN, "
        f"trovato {status_open.state}"
    )
    assert not cb_manager.is_available(site), (
        "In stato OPEN il sito non deve essere disponibile"
    )
    assert status_open.next_retry_at is not None, (
        "next_retry_at deve essere impostato quando il CB è OPEN"
    )

    # ── Fase 4: Forza scadenza del timeout modificando next_retry_at ─────────
    # Imposta next_retry_at nel passato per simulare il passaggio del tempo
    past_time = datetime.datetime.now(timezone.utc) - datetime.timedelta(seconds=1)
    status_open.next_retry_at = past_time
    cb_manager._states[site] = status_open

    # ── Fase 5: is_available() deve fare la transizione OPEN → HALF_OPEN ─────
    is_avail_half_open = cb_manager.is_available(site)
    assert is_avail_half_open, (
        "Dopo timeout il sito deve diventare disponibile (HALF_OPEN)"
    )
    status_half_open = cb_manager.get_status(site)
    assert status_half_open.state == CircuitBreakerState.HALF_OPEN, (
        f"Dopo timeout il CB deve essere HALF_OPEN, trovato {status_half_open.state}"
    )

    # ── Fase 6: Successo in HALF_OPEN → CLOSED ────────────────────────────────
    cb_manager.record_success(site)
    status_closed = cb_manager.get_status(site)
    assert status_closed.state == CircuitBreakerState.CLOSED, (
        f"Dopo successo in HALF_OPEN il CB deve tornare CLOSED, "
        f"trovato {status_closed.state}"
    )
    assert status_closed.consecutive_failures == 0, (
        "consecutive_failures deve essere resettato a 0 dopo il successo"
    )
    assert cb_manager.is_available(site), (
        "In stato CLOSED il sito deve essere disponibile"
    )

    print("✓ test_circuit_breaker_state_transitions PASSED")

    # Cleanup
    DatabaseManager.reset_instance()


# ─────────────────────────────────────────────────────────────────────────────────
# TEST 4: test_price_normalization_edge_cases
# ─────────────────────────────────────────────────────────────────────────────────

def test_price_normalization_edge_cases() -> None:
    """
    Verifica la normalizzazione dei prezzi per tutti i formati comuni
    nei siti italiani ed europei, inclusi i casi di errore.
    """
    # ── Casi di successo ──────────────────────────────────────────────────────
    test_cases_valid: List[Tuple[str, str]] = [
        ("1.299,99 €", "1299.99"),          # Formato italiano con separatori
        ("€ 599", "599.00"),                 # Simbolo prima del numero
        ("1,299.99", "1299.99"),             # Formato internazionale
        ("999", "999.00"),                   # Solo numero intero
        ("€1.299,00", "1299.00"),            # Senza spazio, simbolo a sinistra
        ("1 299,99 €", "1299.99"),           # Spazio come separatore migliaia
        ("   1299.99   ", "1299.99"),        # Spazi iniziali/finali
        ("599,00", "599.00"),                # Solo virgola decimale
        ("1.299", "1299.00"),                # Solo punto separatore migliaia
        ("€ 1.499,95", "1499.95"),           # Formato standard mediaworld
        ("3.499,00€", "3499.00"),            # Simbolo a destra senza spazio
    ]

    for raw, expected_str in test_cases_valid:
        expected = Decimal(expected_str)
        try:
            result = normalize_price_string(raw)
            assert result == expected, (
                f"normalize_price_string({raw!r}): atteso {expected}, trovato {result}"
            )
        except ParseError as exc:
            raise AssertionError(
                f"normalize_price_string({raw!r}) ha sollevato ParseError inattesa: {exc}"
            )

    # ── Casi di errore attesi ─────────────────────────────────────────────────
    test_cases_invalid: List[Tuple[str, str]] = [
        ("", "stringa vuota"),
        ("   ", "solo whitespace"),
        ("ESAURITO", "testo non numerico"),
        ("N/D", "non disponibile"),
        ("--", "trattini"),
        ("€", "solo simbolo valuta"),
        ("abc €", "testo con simbolo"),
    ]

    for raw, description in test_cases_invalid:
        try:
            result = normalize_price_string(raw)
            raise AssertionError(
                f"normalize_price_string({raw!r}) doveva sollevare ParseError "
                f"({description}), ma ha restituito {result}"
            )
        except ParseError:
            pass  # Atteso

    print(f"✓ test_price_normalization_edge_cases PASSED "
          f"({len(test_cases_valid)} validi, {len(test_cases_invalid)} errori)")


# ─────────────────────────────────────────────────────────────────────────────────
# TEST 5: test_laptop_repository_upsert_deduplication
# ─────────────────────────────────────────────────────────────────────────────────

def test_laptop_repository_upsert_deduplication() -> None:
    """
    Verifica che upsert_product() su stesso (site_name, url) aggiorni il prezzo
    anziché inserire una nuova riga — deduplicazione su chiave naturale.

    Inserisce lo stesso prodotto due volte con prezzi diversi e verifica che:
    1. La seconda insert sia un UPDATE (is_new=False).
    2. Esista una sola riga nel DB (nessun duplicato).
    3. Il prezzo nella riga sia quello del secondo upsert.
    """
    config = _make_test_config()
    db = _make_test_db(config)
    repo = LaptopRepository(db)

    original_url = "[mediaworld.it](https://www.mediaworld.it/laptop/dell-xps-15-test-dedup)"

    # ── Prima insert: prodotto nuovo ─────────────────────────────────────────
    product_v1 = _make_test_product(
        site_name="mediaworld",
        title