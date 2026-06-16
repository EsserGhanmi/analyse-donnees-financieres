from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {"Date", "Close"}


def load_prices(csv_path: Path) -> pd.DataFrame:
    """Load and validate a stock price history CSV."""
    data = pd.read_csv(csv_path)
    missing_columns = REQUIRED_COLUMNS.difference(data.columns)

    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Colonnes manquantes dans le CSV: {missing}")

    data = data.copy()
    data["Date"] = pd.to_datetime(data["Date"], errors="raise")
    data["Close"] = pd.to_numeric(data["Close"], errors="raise")
    data = data.sort_values("Date").reset_index(drop=True)

    if data["Close"].isna().any():
        raise ValueError("La colonne Close contient des valeurs vides.")

    if len(data) < 2:
        raise ValueError("Le CSV doit contenir au moins deux lignes de prix.")

    return data


def enrich_prices(data: pd.DataFrame, moving_average_window: int) -> pd.DataFrame:
    """Add daily return and moving average columns."""
    if moving_average_window < 2:
        raise ValueError("La fenetre de moyenne mobile doit etre superieure ou egale a 2.")

    enriched = data.copy()
    enriched["Daily Variation %"] = enriched["Close"].pct_change() * 100
    enriched[f"MA {moving_average_window}"] = (
        enriched["Close"].rolling(window=moving_average_window).mean()
    )
    return enriched


def build_summary(enriched: pd.DataFrame, moving_average_window: int) -> dict[str, object]:
    daily_returns = enriched["Daily Variation %"].dropna()
    start_price = float(enriched["Close"].iloc[0])
    end_price = float(enriched["Close"].iloc[-1])
    total_return = ((end_price / start_price) - 1) * 100

    return {
        "start_date": enriched["Date"].iloc[0].strftime("%Y-%m-%d"),
        "end_date": enriched["Date"].iloc[-1].strftime("%Y-%m-%d"),
        "start_price": round(start_price, 2),
        "end_price": round(end_price, 2),
        "average_daily_return_percent": round(float(daily_returns.mean()), 4),
        "total_return_percent": round(total_return, 4),
        "moving_average_window": moving_average_window,
        "highest_close": round(float(enriched["Close"].max()), 2),
        "lowest_close": round(float(enriched["Close"].min()), 2),
    }


def save_chart(enriched: pd.DataFrame, moving_average_window: int, output_path: Path) -> None:
    try:
        import matplotlib.pyplot as plt
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "matplotlib est requis pour generer le graphique. "
            "Installe les dependances avec: pip install -r requirements.txt"
        ) from exc

    ma_column = f"MA {moving_average_window}"

    plt.figure(figsize=(11, 6))
    plt.plot(enriched["Date"], enriched["Close"], label="Cours de cloture", linewidth=2)
    plt.plot(enriched["Date"], enriched[ma_column], label=f"Moyenne mobile {moving_average_window}j", linewidth=2)
    plt.title("Tendance du cours de cloture")
    plt.xlabel("Date")
    plt.ylabel("Prix")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def run_analysis(input_path: Path, output_dir: Path, moving_average_window: int) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)

    prices = load_prices(input_path)
    enriched = enrich_prices(prices, moving_average_window)
    summary = build_summary(enriched, moving_average_window)

    enriched_output = output_dir / "analyse_financiere.csv"
    summary_output = output_dir / "resume.json"
    chart_output = output_dir / "tendance.png"

    enriched.to_csv(enriched_output, index=False)
    summary_output.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    save_chart(enriched, moving_average_window, chart_output)

    return {
        "summary": summary,
        "enriched_csv": str(enriched_output),
        "summary_json": str(summary_output),
        "chart": str(chart_output),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analyse un historique boursier depuis un CSV.")
    parser.add_argument("--input", type=Path, default=Path("data/prix_exemple.csv"), help="Chemin du CSV d'entree.")
    parser.add_argument("--output", type=Path, default=Path("outputs"), help="Dossier de sortie.")
    parser.add_argument("--window", type=int, default=5, help="Fenetre de moyenne mobile.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = run_analysis(args.input, args.output, args.window)

    print("Analyse terminee.")
    print(f"CSV enrichi : {result['enriched_csv']}")
    print(f"Resume JSON : {result['summary_json']}")
    print(f"Graphique   : {result['chart']}")


if __name__ == "__main__":
    main()
