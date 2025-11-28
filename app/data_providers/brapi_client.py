from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import requests

from app.config import settings
from app.core.models import AssetSnapshot, AssetType, Dividend

logger = logging.getLogger(__name__)


class BrapiClient:
    """Cliente simples para consumir a brapi.dev e montar AssetSnapshot."""

    def __init__(self, token: Optional[str] = None) -> None:
        self.base_url = settings.brapi_base_url.rstrip("/")
        self.token = token or settings.brapi_token

    def _get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        params = params or {}
        if self.token:
            params["token"] = self.token

        logger.debug("GET %s params=%s", url, params)
        resp = requests.get(url, params=params, timeout=30)
        resp.raise_for_status()
        return resp.json()

    def get_stock_universe(self, limit: int) -> List[str]:
        """Puxa lista de tickers de ações (B3)."""
        data = self._get("/quote/list", {"sortBy": "marketCap", "sortOrder": "desc"})
        stocks = data.get("stocks", [])
        tickers = [s.get("stock") for s in stocks if s.get("stock")]  # type: ignore
        return tickers[:limit]

    def get_fii_universe(self, limit: int) -> List[str]:
        """Puxa lista de tickers de FIIs."""
        data = self._get("/quote/list", {"sortBy": "marketCap", "sortOrder": "desc"})
        funds = data.get("funds", [])
        tickers = [f.get("stock") for f in funds if f.get("stock")]  # type: ignore
        return tickers[:limit]

    def get_asset_snapshot(self, ticker: str, asset_type: AssetType) -> Optional[AssetSnapshot]:
        """Busca dados de um ticker específico."""
        try:
            data = self._get(f"/quote/{ticker}", {"fundamental": "true", "dividends": "true"})
        except Exception as e:
            logger.warning("Erro consultando %s: %s", ticker, e)
            return None

        results = data.get("results", [])
        if not results:
            return None

        r = results[0]

        price = float(r.get("regularMarketPrice") or r.get("close") or 0.0)
        dy_raw = r.get("dividendYield")

        sector = r.get("sector") or r.get("industry") or ""
        long_name = r.get("longName") or r.get("shortName") or ticker

        dividends_raw = r.get("dividendsData") or []
        dividends: List[Dividend] = []
        total_last_12m = 0.0
        cutoff = datetime.utcnow() - timedelta(days=365)
        for d in dividends_raw:
            try:
                amount = float(d.get("cashAmount") or 0.0)
                payment_date = d.get("paymentDate")
                ex_date = d.get("exDividendDate")

                dividends.append(
                    Dividend(
                        payment_date=payment_date,
                        ex_date=ex_date,
                        amount=amount,
                    )
                )

                if payment_date:
                    try:
                        dt_payment = datetime.fromisoformat(str(payment_date))
                        if dt_payment >= cutoff:
                            total_last_12m += amount
                    except Exception:
                        pass
            except Exception:
                continue

        dy = float(dy_raw) if dy_raw is not None else 0.0
        if dy == 0.0 and price > 0 and total_last_12m > 0:
            dy = total_last_12m / price

        return AssetSnapshot(
            ticker=ticker,
            name=long_name,
            asset_type=asset_type,
            sector=sector,
            price=price,
            dy=dy,
            dividends=dividends,
        )

    def get_assets_bulk(self, tickers: List[str], asset_type: AssetType) -> List[AssetSnapshot]:
        snapshots: List[AssetSnapshot] = []
        for t in tickers:
            snap = self.get_asset_snapshot(t, asset_type)
            if snap:
                snapshots.append(snap)
        return snapshots
