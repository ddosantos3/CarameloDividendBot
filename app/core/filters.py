from __future__ import annotations

from datetime import datetime
from typing import Iterable, List, Set

from app.config import settings
from app.core.models import AssetSnapshot, AssetType

# Setores tradicionalmente mais previsíveis para dividendos
STABLE_SECTORS = {
    "utilities",
    "electric utilities",
    "energia",
    "energia elétrica",
    "saneamento",
    "telecom",
    "communications",
    "financial services",
    "banks",
    "bancos",
    "insurance",
    "seguradoras",
    "concessions",
    "holding",
}


def _count_dividend_years(dividends: List) -> int:
    years: Set[int] = set()
    for d in dividends:
        date_raw = d.payment_date or d.ex_date
        if not date_raw:
            continue
        try:
            year = datetime.fromisoformat(str(date_raw)).year
        except Exception:
            # formatações estranhas, tenta só pegar o prefixo
            try:
                year = int(str(date_raw)[:4])
            except Exception:
                continue
        years.add(year)
    return len(years)


def _has_min_history(asset: AssetSnapshot) -> bool:
    if asset.asset_type == AssetType.STOCK:
        min_years = settings.min_dividend_years_stock
    else:
        min_years = settings.min_dividend_years_fii

    years = _count_dividend_years(asset.dividends)
    if years >= min_years:
        return True

    # fallback leve: aceita se pelo menos existe alguma recorrência mínima de pagamentos
    return len(asset.dividends) >= max(2, min_years - 1)


def _score_stock(asset: AssetSnapshot) -> float:
    dy_component = asset.dy / settings.target_dy_stock if settings.target_dy_stock > 0 else 0
    history_component = 1.2 if _has_min_history(asset) else 0.7

    sector_text = (asset.sector or "").lower()
    sector_component = 1.1 if any(s in sector_text for s in STABLE_SECTORS) else 0.95

    return max(0.0, dy_component * history_component * sector_component)


def _score_fii(asset: AssetSnapshot) -> float:
    target = settings.target_dy_fii if settings.target_dy_fii > 0 else settings.min_dy_fii
    dy_component = asset.dy / target if target > 0 else 0
    history_component = 1.15 if _has_min_history(asset) else 0.85
    return max(0.0, dy_component * history_component)


def _passes_minimums(asset: AssetSnapshot) -> bool:
    if asset.price <= 0.0:
        return False

    if not _has_min_history(asset):
        return False

    if asset.asset_type == AssetType.STOCK:
        return asset.dy >= settings.min_dy_stock
    else:
        return asset.dy >= settings.min_dy_fii


def filter_and_score_assets(assets: Iterable[AssetSnapshot]) -> List[AssetSnapshot]:
    candidates: List[AssetSnapshot] = []

    for a in assets:
        if not _passes_minimums(a):
            continue

        if a.asset_type == AssetType.STOCK:
            a.score = _score_stock(a)
        else:
            a.score = _score_fii(a)

        if a.score > 0:
            candidates.append(a)

    candidates.sort(key=lambda x: (x.score, x.dy), reverse=True)
    return candidates
