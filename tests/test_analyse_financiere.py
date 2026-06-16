from pathlib import Path

import pandas as pd
import pytest

from src.analyse_financiere import build_summary, enrich_prices, load_prices, run_analysis


def test_load_prices_sorts_dates(tmp_path: Path) -> None:
    csv_path = tmp_path / "prices.csv"
    csv_path.write_text("Date,Close\n2026-01-03,102\n2026-01-02,100\n", encoding="utf-8")

    data = load_prices(csv_path)

    assert list(data["Close"]) == [100, 102]


def test_enrich_prices_adds_daily_variation_and_moving_average() -> None:
    data = pd.DataFrame(
        {
            "Date": pd.to_datetime(["2026-01-02", "2026-01-03", "2026-01-04"]),
            "Close": [100.0, 110.0, 121.0],
        }
    )

    enriched = enrich_prices(data, moving_average_window=2)

    assert enriched["Daily Variation %"].iloc[1] == pytest.approx(10.0)
    assert enriched["Daily Variation %"].iloc[2] == pytest.approx(10.0)
    assert enriched["MA 2"].iloc[2] == pytest.approx(115.5)


def test_build_summary_calculates_returns() -> None:
    data = pd.DataFrame(
        {
            "Date": pd.to_datetime(["2026-01-02", "2026-01-03", "2026-01-04"]),
            "Close": [100.0, 110.0, 121.0],
        }
    )
    enriched = enrich_prices(data, moving_average_window=2)

    summary = build_summary(enriched, moving_average_window=2)

    assert summary["average_daily_return_percent"] == pytest.approx(10.0)
    assert summary["total_return_percent"] == pytest.approx(21.0)
    assert summary["highest_close"] == 121.0


def test_run_analysis_creates_outputs(tmp_path: Path) -> None:
    pytest.importorskip("matplotlib.pyplot")

    csv_path = tmp_path / "prices.csv"
    output_dir = tmp_path / "outputs"
    csv_path.write_text(
        "Date,Close\n2026-01-02,100\n2026-01-03,101\n2026-01-04,102\n",
        encoding="utf-8",
    )

    result = run_analysis(csv_path, output_dir, moving_average_window=2)

    assert Path(result["enriched_csv"]).exists()
    assert Path(result["summary_json"]).exists()
    assert Path(result["chart"]).exists()
