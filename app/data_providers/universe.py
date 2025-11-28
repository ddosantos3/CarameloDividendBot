from __future__ import annotations

import logging
from io import StringIO
from typing import List, Sequence

import pandas as pd
import requests

logger = logging.getLogger(__name__)

IBOV_URLS: Sequence[str] = [
    "https://en.wikipedia.org/wiki/Ibovespa",
    "https://pt.wikipedia.org/wiki/Ibovespa",
]

IFIX_URLS: Sequence[str] = [
    "https://en.wikipedia.org/wiki/Índice_de_Fundos_de_Investimento_Imobiliário",
    "https://pt.wikipedia.org/wiki/Índice_de_Fundos_de_Investimento_Imobiliário",
]

# Fallback curto (apenas para contingência se todas as fontes grátis falharem)
IBOV_FALLBACK = [
    "PETR4",
    "VALE3",
    "ITUB4",
    "BBDC4",
    "BBAS3",
    "ITSA4",
    "ABEV3",
    "B3SA3",
    "WEGE3",
    "SUZB3",
    "TAEE11",
    "CMIG4",
    "CPLE6",
    "EQTL3",
    "EGIE3",
    "GGBR4",
    "CSNA3",
    "VIVT3",
    "RADL3",
    "ALUP11",
    "SANB11",
    "BBSE3",
    "PETR3",
    "RAIZ4",
    "BBAS3",
    "ITSA4",
    "BBDC4",
    "ENEV3",
    "SLCE3",
    "ITUB4",
]

IFIX_FALLBACK = [
    "HGLG11",
    "KNRI11",
    "MXRF11",
    "XPLG11",
    "VISC11",
    "CPTS11",
    "BTLG11",
    "RBRF11",
    "XPML11",
    "XPIN11",
    "HGRU11",
    "HGRE11",
    "VGIR11",
    "VGIP11",
    "IRDM11",
    "DEVA11",
    "PVBI11",
    "HCTR11",
    "HGBS11",
    "RECT11",
    "RZAG11",
    "KNCR11",
    "KNHY11",
    "HABT11",
    "CPTS11",
    "GGRC11",
    "PLCR11",
]


def _extract_tickers_from_wikipedia(urls: Sequence[str]) -> List[str]:
    for url in urls:
        try:
            resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
            resp.raise_for_status()
            tables = pd.read_html(StringIO(resp.text))
        except Exception as e:
            logger.debug("Falha lendo tabelas de %s: %s", url, e)
            continue

        for df in tables:
            candidate_cols = [
                c
                for c in df.columns
                if any(
                    token in str(c).lower()
                    for token in ("ticker", "código", "code", "negociação", "mnemônico", "papel")
                )
            ]
            if not candidate_cols:
                continue

            col = candidate_cols[0]
            tickers = (
                df[col]
                .dropna()
                .astype(str)
                .str.upper()
                .str.replace(".SA", "", regex=False)
                .str.replace("F", "", regex=False)
            )

            clean: List[str] = []
            seen = set()
            for t in tickers:
                tk = t.strip()
                if not tk or tk in seen:
                    continue
                seen.add(tk)
                clean.append(tk)

            if clean:
                return clean

    return []


def _extract_from_fundamentus(url: str) -> List[str]:
    """Scrape simples do Fundamentus (gratuito) para obter a coluna Papel."""
    try:
        resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
        resp.raise_for_status()
        tables = pd.read_html(StringIO(resp.text))
    except Exception as e:
        logger.debug("Falha lendo Fundamentus %s: %s", url, e)
        return []

    for df in tables:
        if "Papel" not in df.columns:
            continue
        tickers = (
            df["Papel"]
            .dropna()
            .astype(str)
            .str.upper()
            .str.replace(".SA", "", regex=False)
        )
        clean: List[str] = []
        seen = set()
        for t in tickers:
            tk = t.strip()
            if not tk or tk in seen:
                continue
            seen.add(tk)
            clean.append(tk)
        if clean:
            return clean
    return []


def _limit(lst: List[str], n: int) -> List[str]:
    return lst[:n] if n > 0 else lst


def get_stock_universe(limit: int) -> List[str]:
    tickers = _extract_from_fundamentus("https://www.fundamentus.com.br/resultado.php")
    if tickers:
        return _limit(tickers, limit)

    tickers = _extract_tickers_from_wikipedia(IBOV_URLS)
    if tickers:
        return _limit(tickers, limit)

    logger.warning("Não foi possível extrair IBOV de fontes gratuitas; usando fallback curto.")
    return _limit(IBOV_FALLBACK, limit)


def get_fii_universe(limit: int) -> List[str]:
    tickers = _extract_from_fundamentus("https://www.fundamentus.com.br/fii_resultado.php")
    if tickers:
        return _limit(tickers, limit)

    tickers = _extract_tickers_from_wikipedia(IFIX_URLS)
    if tickers:
        return _limit(tickers, limit)

    logger.warning("Não foi possível extrair IFIX de fontes gratuitas; usando fallback curto.")
    return _limit(IFIX_FALLBACK, limit)
