import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import requests


OUTPUT_DIRECTORY = Path(__file__).resolve().parent
COLUMNS = ["name", "capital", "population", "area"]


def main() -> None:
    parser = argparse.ArgumentParser(description="Export and plot countries from the API")
    parser.add_argument("--api-url", default="http://127.0.0.1:8001")
    args = parser.parse_args()

    response = requests.get(f"{args.api_url.rstrip('/')}/countries", timeout=30)
    response.raise_for_status()
    countries = response.json()
    if not isinstance(countries, list):
        raise ValueError("The API did not return a list of countries")
    if any(not isinstance(country, dict) or not all(key in country for key in COLUMNS)
           for country in countries):
        raise ValueError("The API returned a country with missing fields")

    frame = pd.DataFrame(countries, columns=COLUMNS)
    frame["population"] = pd.to_numeric(frame["population"], errors="raise")
    frame["area"] = pd.to_numeric(frame["area"], errors="raise")
    print(frame.to_string(index=False))

    csv_path = OUTPUT_DIRECTORY / "exported_countries.csv"
    chart_path = OUTPUT_DIRECTORY / "population_vs_area.png"
    frame.to_csv(csv_path, index=False, encoding="utf-8-sig")

    fig, axis = plt.subplots(figsize=(10, 6))
    axis.scatter(frame["population"], frame["area"], alpha=0.75)
    axis.set_title("Country Population vs Area")
    axis.set_xlabel("Population")
    axis.set_ylabel("Area (sq. km)")
    axis.grid(True, alpha=0.4)
    fig.tight_layout()
    fig.savefig(chart_path, dpi=150)
    plt.close(fig)
    print(f"Saved {csv_path.name} and {chart_path.name} in {OUTPUT_DIRECTORY}")


if __name__ == "__main__":
    main()
