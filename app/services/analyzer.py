from __future__ import annotations

import logging
from typing import Any, Dict

from app.ai import DividendAgent
from app.config import settings  # ainda usamos pra DY mínimo etc.
from app.core import AssetType, filter_and_score_assets
from app.data_providers.universe import get_fii_universe, get_stock_universe
from app.data_providers.yahoo_client import YahooB3Client

logger = logging.getLogger(__name__)


def run_full_analysis() -> Dict[str, Any]:
    """Executa o fluxo completo de análise com dados gratuitos (Yahoo) e universo dinâmico."""

    client = YahooB3Client()

    # 1) Universo de ativos (IBOV/IFIX) coletado automaticamente da Wikipedia; fallback interno
    stock_universe = get_stock_universe(settings.universe_stock_limit)
    fii_universe = get_fii_universe(settings.universe_fii_limit)

    logger.info("Universe ações: %d | FIIs: %d", len(stock_universe), len(fii_universe))

    # 2) Fotos dos ativos
    stock_snaps = client.get_assets_bulk(stock_universe, AssetType.STOCK)
    fii_snaps = client.get_assets_bulk(fii_universe, AssetType.FII)

    # 3) Filtros e score (Bazin + FIIs)
    filtered_stocks = filter_and_score_assets(stock_snaps)
    filtered_fiis = filter_and_score_assets(fii_snaps)

    top_stocks = filtered_stocks[: settings.top_stocks]
    top_fiis = filtered_fiis[: settings.top_fiis]

    logger.info(
        "Top selecionados -> ações: %d | FIIs: %d",
        len(top_stocks),
        len(top_fiis),
    )

    if not top_stocks and not top_fiis:
        return {
            "status": "no_candidates",
            "message": "Nenhum ativo passou nos filtros mínimos. Ajuste seus parâmetros, "
            "universo ou lista de tickers.",
            "params": {
                "min_dy_stock": settings.min_dy_stock,
                "target_dy_stock": settings.target_dy_stock,
                "min_dy_fii": settings.min_dy_fii,
            },
            "stocks": [],
            "fiis": [],
            "analysis_text": "",
        }

    # 4) IA monta o relatório
    agent = DividendAgent()
    analysis_text = agent.get_analysis(top_stocks, top_fiis)

    def serialize_asset(a):
        return {
            "ticker": a.ticker,
            "name": a.name,
            "asset_type": a.asset_type.value,
            "sector": a.sector,
            "price": a.price,
            "dy": a.dy,
            "score": a.score,
        }

    return {
        "status": "ok",
        "params": {
            "min_dy_stock": settings.min_dy_stock,
            "target_dy_stock": settings.target_dy_stock,
            "min_dy_fii": settings.min_dy_fii,
            "top_stocks": settings.top_stocks,
            "top_fiis": settings.top_fiis,
            "universe_stock_size": len(stock_universe),
            "universe_fii_size": len(fii_universe),
        },
        "stocks": [serialize_asset(a) for a in top_stocks],
        "fiis": [serialize_asset(a) for a in top_fiis],
        "analysis_text": analysis_text,
    }
