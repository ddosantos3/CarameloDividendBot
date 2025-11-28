from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional


class AssetType(str, Enum):
    STOCK = "stock"
    FII = "fii"


@dataclass
class Dividend:
    payment_date: Optional[str]
    ex_date: Optional[str]
    amount: float


@dataclass
class AssetSnapshot:
    """Foto simplificada de um ativo no momento da consulta."""

    ticker: str
    name: str
    asset_type: AssetType
    sector: str
    price: float
    dy: float
    dividends: List[Dividend] = field(default_factory=list)
    score: float = 0.0
