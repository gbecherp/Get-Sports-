from __future__ import annotations

import re
from typing import Optional
from bs4 import BeautifulSoup


def select_text(soup: BeautifulSoup, selector: Optional[str]) -> str:
    """Extrai texto limpo do primeiro elemento que bater no selector."""
    if not selector:
        return ""
    el = soup.select_one(selector)
    if not el:
        return ""
    return " ".join(el.get_text(" ", strip=True).split())


_PHONE_RE = re.compile(r"(\+?\d[\d\s().-]{8,}\d)")
_EMAIL_RE = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.I)
_IG_RE = re.compile(r"(?:instagram\.com/|@)([A-Za-z0-9._]{2,30})", re.I)


def extract_contacts(text: str) -> dict:
    """Extrai contatos básicos (phone/email/instagram) de um texto qualquer."""
    phones = list({re.sub(r"\s+", " ", p).strip() for p in _PHONE_RE.findall(text or "")})
    emails = list({e.lower() for e in _EMAIL_RE.findall(text or "")})
    igs = list({m if m.startswith("@") else f"@{m}" for m in _IG_RE.findall(text or "")})
    return {
        "phones": phones,
        "emails": emails,
        "instagrams": igs,
    }
