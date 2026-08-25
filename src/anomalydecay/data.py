"""Download and normalize the public data used by the study.

OSAP's portfolio-return API returns returns in percentage points.  This module
converts them to decimal returns and writes a manifest beside each cached file.
No raw stock fundamentals are required for Phase 0.
"""

from __future__ import annotations

import json
import time
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

OSAP_RELEASE = 202510
OSAP_RELEASE_LABEL = "October 2025 release (OSAP v2.0.0)"
OSAP_SOURCE_URL = "https://www.openassetpricing.com/data/"
FRENCH_SOURCE_URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html"


def project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def raw_dir() -> Path:
    path = project_root() / "data" / "raw"
    path.mkdir(parents=True, exist_ok=True)
    return path


def processed_dir() -> Path:
    path = project_root() / "data" / "processed"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _write_manifest(path: Path, source: str, details: dict[str, Any]) -> None:
    manifest = {
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "source": source,
        "details": details,
    }
    path.with_suffix(path.suffix + ".manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8"
    )


def download_osap_signal_doc(force: bool = False) -> pd.DataFrame:
    """Download OSAP's signal documentation and cache the exact release used."""
    path = raw_dir() / "osap_signal_doc_202510.csv"
    if path.exists() and not force:
        return pd.read_csv(path)

    import openassetpricing as oap

    frame = oap.OpenAP(OSAP_RELEASE).dl_signal_doc("pandas")
    frame.to_csv(path, index=False)
    _write_manifest(path, OSAP_SOURCE_URL, {"release": OSAP_RELEASE_LABEL, "rows": len(frame)})
    return frame


def download_osap_portfolio(
    predictor: str = "BM", force: bool = False
) -> pd.DataFrame:
    """Download one OSAP original-paper portfolio file for ``predictor``."""
    path = raw_dir() / f"osap_op_{predictor.lower()}_202510.csv"
    if path.exists() and not force:
        return pd.read_csv(path)

    import openassetpricing as oap

    frame = oap.OpenAP(OSAP_RELEASE).dl_port("op", "pandas", [predictor])
    frame.to_csv(path, index=False)
    _write_manifest(
        path,
        OSAP_SOURCE_URL,
        {
            "release": OSAP_RELEASE_LABEL,
            "download_method": "OpenAP.dl_port('op', 'pandas', [predictor])",
            "predictor": predictor,
            "rows": len(frame),
        },
    )
    return frame


def download_osap_variant_ports(data_name: str, force: bool = False) -> pd.DataFrame:
    """Download and cache one OSAP portfolio variant release-wide.

    ``data_name`` is one of the names reported by ``OpenAP.list_port()`` such
    as ``op``, ``deciles_ew``, ``deciles_vw``, ``ex_nyse_p20_me``, or
    ``ex_price5``. All variants share the ``op`` row schema including LS rows,
    which was verified against ``deciles_vw`` on this environment.
    """
    safe_name = data_name.replace("/", "_")
    path = raw_dir() / f"osap_{safe_name}_202510.csv"
    if path.exists() and not force:
        return pd.read_csv(path)

    import openassetpricing as oap

    last_error: Exception | None = None
    for attempt in range(4):
        try:
            frame = oap.OpenAP(OSAP_RELEASE).dl_port(data_name, "pandas")
            break
        except Exception as exc:  # transient upstream Google Drive failures
            last_error = exc
            if attempt == 3:
                raise RuntimeError(
                    f"OSAP variant {data_name!r} download failed after 4 attempts. "
                    "Check connectivity to drive.google.com and retry."
                ) from exc
            time.sleep(2**attempt)
    frame.to_csv(path, index=False)
    _write_manifest(
        path,
        OSAP_SOURCE_URL,
        {
            "release": OSAP_RELEASE_LABEL,
            "download_method": f"OpenAP.dl_port({data_name!r}, 'pandas')",
            "rows": len(frame),
        },
    )
    return frame


def download_osap_portfolios(force: bool = False) -> pd.DataFrame:
    """Download and cache all original-paper OSAP portfolio rows once."""
    return download_osap_variant_ports("op", force=force)


def normalize_long_short_panel(frame: pd.DataFrame, predictors: list[str]) -> pd.DataFrame:
    """Normalize selected LS rows from the release-wide OSAP download."""
    required = {"signalname", "port", "date", "ret"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"OSAP portfolio data is missing columns: {sorted(missing)}")
    result = frame.loc[
        frame["signalname"].isin(predictors) & frame["port"].astype(str).eq("LS")
    ].copy()
    result["month"] = pd.to_datetime(result["date"], errors="raise")
    result["return"] = pd.to_numeric(result["ret"], errors="raise") / 100.0
    result = result.rename(columns={"signalname": "anomaly"})
    result = result[["anomaly", "month", "return"]].sort_values(["anomaly", "month"])
    if result.empty:
        raise ValueError("No selected predictors have LS observations")
    if result.duplicated(["anomaly", "month"]).any():
        raise ValueError("Duplicate anomaly-month observations found")
    return result.reset_index(drop=True)


def normalize_long_short(frame: pd.DataFrame, predictor: str = "BM") -> pd.DataFrame:
    """Return a canonical monthly long-short series in decimal return units."""
    required = {"signalname", "port", "date", "ret"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"OSAP portfolio data is missing columns: {sorted(missing)}")

    result = frame.loc[
        frame["signalname"].eq(predictor) & frame["port"].astype(str).eq("LS")
    ].copy()
    if result.empty:
        raise ValueError(f"No LS observations found for OSAP predictor {predictor!r}")

    result["month"] = pd.to_datetime(result["date"], errors="raise")
    result["return"] = pd.to_numeric(result["ret"], errors="raise") / 100.0
    result["anomaly"] = predictor
    result = result[["anomaly", "month", "return"]].sort_values("month")
    if result["month"].duplicated().any():
        raise ValueError(f"Duplicate months found for {predictor!r}")
    return result.reset_index(drop=True)


def download_french_factors(
    dataset: str = "F-F_Research_Data_5_Factors_2x3", start: date | None = None
) -> pd.DataFrame:
    """Download a Ken French monthly factor dataset through pandas-datareader."""
    from pandas_datareader import data as web

    frame = web.DataReader(dataset, "famafrench", start=start)
    path = raw_dir() / f"ken_french_{dataset}.csv"
    frame[0].to_csv(path)
    _write_manifest(path, FRENCH_SOURCE_URL, {"dataset": dataset, "table": 0})
    return frame[0]


def ensure_french_factors(dataset: str = "F-F_Research_Data_5_Factors_2x3") -> pd.DataFrame:
    """Return cached French factors, re-downloading when the cache starts too late."""
    path = raw_dir() / f"ken_french_{dataset}.csv"
    if path.exists():
        cached = pd.read_csv(path, index_col=0)
        first_year = int(str(cached.index[0])[:4])
        if first_year <= 1963:
            return cached
    return download_french_factors(dataset=dataset, start=date(1926, 7, 1))


def results_dir() -> Path:
    """Directory for regenerable analysis outputs (figures, derived tables)."""
    path = project_root() / "results"
    path.mkdir(parents=True, exist_ok=True)
    return path
