from __future__ import annotations

import datetime as dt_mod
import logging
from pathlib import Path
from typing import List, Optional

import pandas as pd
import yfinance as yf

from app.core.models import AssetSnapshot, AssetType, Dividend

logger = logging.getLogger(__name__)

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def _load_universe(filename: str) -> List[str]:
    """
    Lê um arquivo de texto com 1 ticker por linha e devolve a lista em maiúsculo.
    """
    path = DATA_DIR / filename
    if not path.exists():
        logger.warning("Arquivo de universo não encontrado: %s", path)
        return []

    tickers: List[str] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            t = line.strip().upper()
            if t:
                tickers.append(t)
    return tickers


class YahooB3Client:
    """
    Cliente baseado em Yahoo Finance (via yfinance) para B3.
    Usa sufixo .SA nos tickers e monta os AssetSnapshot que o resto do código já entende.
    """

    def __init__(self) -> None:
        # aqui você poderia colocar config extra se quiser
        pass

    def get_stock_universe(self) -> List[str]:
        return _load_universe("universe_stocks.txt")

    def get_fii_universe(self) -> List[str]:
        return _load_universe("universe_fiis.txt")

    @staticmethod
    def _to_symbol(ticker: str) -> str:
        # B3 no Yahoo normalmente é TICKER.SA (ações e FIIs)
        return ticker.upper() + ".SA"

    def get_asset_snapshot(self, ticker: str, asset_type: AssetType) -> Optional[AssetSnapshot]:
        """
        Usa yfinance pra:
        - buscar histórico de 1 ano
        - calcular preço atual (último fechamento)
        - calcular DY dos últimos 12 meses (soma dos dividendos do período / preço)
        """
        symbol = self._to_symbol(ticker)
        tk = yf.Ticker(symbol)

        try:
            hist = tk.history(period="1y", auto_adjust=False)
        except Exception as e:
            logger.warning("Erro baixando histórico de %s: %s", symbol, e)
            return None

        if hist.empty:
            logger.warning("Histórico vazio para %s", symbol)
            return None

        price = float(hist["Close"].iloc[-1])

        # Dividendos dos últimos 12 meses
        try:
            divs = tk.dividends
        except Exception:
            divs = pd.Series(dtype="float64")

        dy = 0.0
        dividends_list: List[Dividend] = []

        if not divs.empty and price > 0:
            last_date = divs.index.max()
            last_12m = divs[divs.index >= (last_date - pd.Timedelta(days=365))]
            total_12m = float(last_12m.sum())
            dy = total_12m / price if price > 0 else 0.0

            for idx, amt in last_12m.items():
                # Deixa o Pylance feliz: garante que é uma data/tempo conhecida
                if isinstance(idx, (pd.Timestamp, dt_mod.datetime, dt_mod.date)):
                    payment_date = idx.strftime("%Y-%m-%d")
                else:
                    payment_date = str(idx)

                dividends_list.append(
                    Dividend(
                        payment_date=payment_date,
                        ex_date=None,
                        amount=float(amt),
                    )
                )

        # Info complementar pra nome e setor (se não vier, usa fallback)
        try:
            info = tk.info
        except Exception:
            info = {}

        name = info.get("longName") or info.get("shortName") or ticker
        sector = info.get("sector") or info.get("industry") or ""

        return AssetSnapshot(
            ticker=ticker,
            name=name,
            asset_type=asset_type,
            sector=sector,
            price=price,
            dy=dy,
            dividends=dividends_list,
        )

    def get_assets_bulk(self, tickers: List[str], asset_type: AssetType) -> List[AssetSnapshot]:
        snapshots: List[AssetSnapshot] = []
        for t in tickers:
            snap = self.get_asset_snapshot(t, asset_type)
            if snap:
                snapshots.append(snap)
        return snapshots
