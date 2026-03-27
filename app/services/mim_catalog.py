"""Supplier catalog loader, parser and filter pipeline."""

from __future__ import annotations

import gzip
import logging
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from io import BytesIO
from xml.etree import ElementTree

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from app.core.config import settings
from app.repositories.commodity import CommodityAggregate


logger = logging.getLogger(__name__)


@dataclass(slots=True)
class SyncResult:
    """Catalog sync parse result."""

    aggregates: list[CommodityAggregate]
    last_modified: str | None
    processed_rows: int


@retry(
    reraise=True,
    stop=stop_after_attempt(4),
    wait=wait_exponential(multiplier=1, min=1, max=20),
    retry=retry_if_exception_type((httpx.HTTPError, TimeoutError)),
)
async def download_catalog(last_modified: str | None = None) -> tuple[bytes, str | None]:
    """Download compressed XML catalog from supplier endpoint."""
    headers = {"Accept-Encoding": "gzip"}
    if last_modified:
        headers["If-Modified-Since"] = last_modified

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.get(settings.mim_catalog_url, headers=headers)
        if response.status_code == 304:
            return b"", last_modified
        response.raise_for_status()
        return response.content, response.headers.get("Last-Modified")


def parse_and_filter_catalog(payload: bytes) -> SyncResult:
    """Parse supplier catalog and return filtered commodity aggregates."""
    if not payload:
        return SyncResult(aggregates=[], last_modified=None, processed_rows=0)

    data = _maybe_unzip(payload)
    root = ElementTree.fromstring(data)
    grouped: dict[int, list[dict[str, str]]] = {}
    processed_rows = 0

    for commodity in root.iter("COMMODITY"):
        processed_rows += 1
        raw = {child.tag: (child.text or "").strip() for child in commodity}
        nncommodif = _to_int(raw.get("NNOMMODIF"))
        if nncommodif is None:
            continue
        grouped.setdefault(nncommodif, []).append(raw)

    aggregates: list[CommodityAggregate] = []
    for nncommodif, rows in grouped.items():
        aggregate = _aggregate_rows(nncommodif, rows)
        if aggregate and _is_match(aggregate):
            aggregates.append(aggregate)

    logger.info("catalog parsed: rows=%s, matched=%s", processed_rows, len(aggregates))
    return SyncResult(
        aggregates=aggregates,
        last_modified=None,
        processed_rows=processed_rows,
    )


def _aggregate_rows(nncommodif: int, rows: list[dict[str, str]]) -> CommodityAggregate | None:
    total_rest = 0
    is_sellout = False
    smnfcode = None
    modifname = ""
    best_price: Decimal | None = None
    best_row: dict[str, str] | None = None

    for row in rows:
        rest = _to_int(row.get("NREST")) or 0
        total_rest += rest
        is_sellout = is_sellout or row.get("SSELLOUT", "").lower() == "да"
        if not smnfcode:
            smnfcode = row.get("SMNFCODE") or None
        if not modifname:
            modifname = row.get("SMODIFNAME", "")

        price = _to_decimal(row.get(settings.price_field))
        if price is None:
            continue
        if best_price is None or price < best_price:
            best_price = price
            best_row = row

    if best_price is None:
        return None

    modifname_lower = modifname.lower()
    is_old = settings.old_mark_substring.lower() in modifname_lower

    return CommodityAggregate(
        nncommodif=nncommodif,
        smnfcode=smnfcode,
        modifname=modifname,
        total_rest=total_rest,
        price_value=best_price,
        price_field=settings.price_field,
        is_sellout=is_sellout,
        is_old_per_name=is_old,
        territory_id=_to_int((best_row or {}).get("TERRITORY_ID")),
        stock_type=(best_row or {}).get("SPLACE") or None,
    )


def _is_match(item: CommodityAggregate) -> bool:
    return item.total_rest >= settings.min_total_rest and (item.is_sellout or item.is_old_per_name)


def _maybe_unzip(payload: bytes) -> bytes:
    if payload[:2] == b"\x1f\x8b":
        return gzip.decompress(payload)
    try:
        return gzip.decompress(payload)
    except OSError:
        return BytesIO(payload).getvalue()


def _to_int(value: str | None) -> int | None:
    if not value:
        return None
    try:
        return int(value)
    except ValueError:
        return None


def _to_decimal(value: str | None) -> Decimal | None:
    if not value:
        return None
    normalized = value.replace(",", ".").strip()
    try:
        return Decimal(normalized)
    except Exception:
        return None


def current_utc() -> datetime:
    """Return timezone-aware UTC now for service timestamps."""
    return datetime.now(UTC)
