
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "outputs"

RAW_FILE = DATA_DIR / "restaurants_raw.csv"
CLEAN_FILE = OUTPUT_DIR / "restaurants_clean.csv"


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)

    # 1. Load raw dataset
    df = pd.read_csv(RAW_FILE)
    raw_rows = len(df)

    # 2. Remove exact duplicate rows
    duplicate_count = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()

    # 3. Standardize city names
    city_aliases = {
        "bangalore": "Bengaluru",
        "bengaluru": "Bengaluru",
        "mumbai": "Mumbai",
        "bombay": "Mumbai",
        "new delhi": "Delhi",
        "delhi": "Delhi",
        "madras": "Chennai",
        "chennai": "Chennai",
        "calcutta": "Kolkata",
        "kolkata": "Kolkata",
        "hyderabad": "Hyderabad",
        "pune": "Pune",
        "ahmedabad": "Ahmedabad"
    }

    df["city"] = (
        df["city"].astype("string").str.strip().str.lower()
        .map(city_aliases)
    )

    tier1_cities = [
        "Bengaluru", "Mumbai", "Delhi", "Chennai",
        "Kolkata", "Hyderabad", "Pune", "Ahmedabad"
    ]

    df = df[df["city"].isin(tier1_cities)].copy()

    # 4. Standardize cuisine names
    df["cuisine"] = (
        df["cuisine"].astype("string")
        .str.strip().str.lower()
        .str.replace("-", " ", regex=False)
        .str.replace(r"\s+", " ", regex=True)
        .str.title()
    )

    cuisine_aliases = {
        "Fastfood": "Fast Food",
        "Healthy Bowls": "Healthy Bowls",
        "North Indian": "North Indian",
        "South Indian": "South Indian"
    }
    df["cuisine"] = df["cuisine"].replace(cuisine_aliases)

    # 5. Standardize chain values
    chain_map = {
        "yes": 1, "y": 1,
        "no": 0, "n": 0
    }

    df["is_chain"] = (
        df["is_chain"].astype("string")
        .str.strip().str.lower()
        .map(chain_map)
    )

    # 6. Correct impossible values
    valid_ratings = df.loc[
        df["rating"].between(0, 5), "rating"
    ]
    rating_mean = valid_ratings.mean()

    df.loc[~df["rating"].between(0, 5), "rating"] = np.nan
    df["rating"] = df["rating"].fillna(rating_mean)

    valid_prices = df.loc[
        df["price_for_two"].between(0, 3000),
        "price_for_two"
    ]
    df.loc[
        df["price_for_two"] > 3000, "price_for_two"
    ] = valid_prices.median()

    valid_orders = df.loc[
        df["monthly_orders"] >= 0, "monthly_orders"
    ]
    df.loc[
        df["monthly_orders"] < 0, "monthly_orders"
    ] = valid_orders.median()

    # 7. Create price tiers
    df["price_tier"] = pd.cut(
        df["price_for_two"],
        bins=[-np.inf, 299, 599, 999, np.inf],
        labels=["Budget", "Mid", "Premium", "Luxe"]
    )

    # 8. Save cleaned dataset
    df.to_csv(CLEAN_FILE, index=False)

    # 9. Save cleaning summary
    summary = pd.DataFrame({
        "metric": [
            "Raw rows",
            "Exact duplicates removed",
            "Cleaned rows",
            "Distinct cities",
            "Distinct cuisines",
            "Missing values"
        ],
        "value": [
            raw_rows,
            duplicate_count,
            len(df),
            df["city"].nunique(),
            df["cuisine"].nunique(),
            int(df.isna().sum().sum())
        ]
    })

    summary.to_csv(
        OUTPUT_DIR / "part_a_cleaning_summary.csv",
        index=False
    )

    # 10. Print results
    print("Part A completed successfully!")
    print("Raw rows:", raw_rows)
    print("Duplicates removed:", duplicate_count)
    print("Cleaned shape:", df.shape)
    print("Distinct cities:", df["city"].nunique())
    print("Distinct cuisines:", df["cuisine"].nunique())
    print("Missing values:", df.isna().sum().sum())
    print("\nPrice tier distribution:")
    print(df["price_tier"].value_counts())

    print("\nFiles saved:")
    print(CLEAN_FILE)
    print(OUTPUT_DIR / "part_a_cleaning_summary.csv")


if __name__ == "__main__":
    main()
