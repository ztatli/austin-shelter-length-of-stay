"""Build the flat table behind the Looker Studio dashboard.

Input : data/raw/aac_intakes_outcomes.csv  (Kaggle, aaronschlegel - intake/outcome pairs)
        data/raw/aac_outcomes.csv          (used only to attach the animal's name)
Output: data/processed/shelter_stays.csv   (one row = one shelter stay of a dog or cat)

Run from the project root:  python src/clean.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed" / "shelter_stays.csv"

LONG_STAY_DAYS = 30   # threshold for the "long stay" flag
TOP_BREEDS = 15       # per species; the rest become "Other"
TOP_COLORS = 10


def los_bucket(days: float) -> str:
    # Numeric prefixes keep the buckets in the right order in Looker Studio (it sorts text A-Z).
    if days < 1:
        return "1. < 1 day"
    if days < 7:
        return "2. 1-6 days"
    if days < 30:
        return "3. 1-4 weeks"
    if days < 90:
        return "4. 1-3 months"
    return "5. 3+ months"


def age_group(days: int) -> str:
    if days < 183:
        return "1. Baby (< 6 mo)"
    if days < 730:
        return "2. Young (6 mo - 2 y)"
    if days < 2555:
        return "3. Adult (2 - 7 y)"
    return "4. Senior (7 y+)"


MIN_GROUP_SIZE = 100  # smaller breed/colour groups give unreliable medians -> "Other"


def top_n(s: pd.Series, n: int, by: pd.Series) -> pd.Series:
    """Keep the n most frequent values (with >= MIN_GROUP_SIZE rows) within each group in `by`;
    label the rest 'Other'."""
    counts = s.groupby(by).value_counts()
    keep = counts[counts >= MIN_GROUP_SIZE].groupby(level=0).head(n).reset_index()
    keep = set(zip(keep.iloc[:, 0], keep.iloc[:, 1]))
    return pd.Series([v if (g, v) in keep else "Other" for g, v in zip(by, s)], index=s.index)


def main() -> None:
    d = pd.read_csv(
        RAW / "aac_intakes_outcomes.csv",
        parse_dates=["intake_datetime", "outcome_datetime"],
    )
    names = (
        pd.read_csv(RAW / "aac_outcomes.csv", usecols=["animal_id", "datetime", "name"],
                    parse_dates=["datetime"])
        .drop_duplicates(["animal_id", "datetime"])
    )

    d = d[d.animal_type.isin(["Dog", "Cat"]) & d.outcome_type.notna()].copy()
    d = d.merge(names, how="left",
                left_on=["animal_id_outcome", "outcome_datetime"],
                right_on=["animal_id", "datetime"])

    # The source intake_number has a few duplicates, so number each animal's stays by intake time.
    d = d.sort_values(["animal_id_outcome", "intake_datetime", "outcome_datetime"]).reset_index(drop=True)
    visit = d.groupby("animal_id_outcome").cumcount() + 1

    out = pd.DataFrame()
    out["stay_id"] = d.animal_id_outcome + "-" + visit.astype(str)
    out["animal_id"] = d.animal_id_outcome
    out["animal_type"] = d.animal_type
    out["intake_date"] = d.intake_datetime.dt.date
    out["outcome_date"] = d.outcome_datetime.dt.date
    out["intake_year"] = d.intake_datetime.dt.year
    out["intake_month"] = d.intake_datetime.dt.month

    out["los_days"] = d.time_in_shelter_days.round(2)
    out["los_bucket"] = d.time_in_shelter_days.map(los_bucket)
    out["long_stay"] = (d.time_in_shelter_days >= LONG_STAY_DAYS).map({True: "Yes", False: "No"})

    out["intake_type"] = d.intake_type
    out["intake_condition"] = d.intake_condition
    out["outcome_type"] = d.outcome_type.replace({
        "Rto-Adopt": "Return to Owner",
        "Disposal": "Other", "Missing": "Other", "Relocate": "Other",
    })
    out["outcome_subtype"] = d.outcome_subtype.fillna("(none)")

    out["age_at_intake_years"] = (d["age_upon_intake_(days)"] / 365).round(2)
    out["age_group"] = d["age_upon_intake_(days)"].map(age_group)

    sex_in = d.sex_upon_intake.fillna("Unknown")
    sex_out = d.sex_upon_outcome.fillna("Unknown")
    out["sex"] = sex_in.str.split().str[-1].replace({"Unknown": "Unknown"})
    out["sterilized_at_intake"] = sex_in.str.startswith(("Neutered", "Spayed")).map({True: "Yes", False: "No"})
    out.loc[sex_in == "Unknown", "sterilized_at_intake"] = "Unknown"
    out["sterilized_in_shelter"] = (
        sex_in.str.startswith("Intact") & sex_out.str.startswith(("Neutered", "Spayed"))
    ).map({True: "Yes", False: "No"})

    # Breed: "Labrador Retriever/Pit Bull" -> first breed; "X Mix" -> X + is_mix flag
    breed = d.breed.str.split("/").str[0]
    out["is_mix"] = (d.breed.str.contains(" Mix") | d.breed.str.contains("/")).map({True: "Yes", False: "No"})
    breed = breed.str.replace(" Mix", "", regex=False).str.strip()
    out["primary_breed"] = top_n(breed, TOP_BREEDS, d.animal_type)
    out["is_pit_bull"] = d.breed.str.contains("Pit Bull").map({True: "Yes", False: "No"})

    # Color: "Black Tabby/White" -> "Black"
    color = d.color.str.split("/").str[0].str.split().str[0]
    out["primary_color"] = top_n(color, TOP_COLORS, d.animal_type)
    out["is_black"] = (color == "Black").map({True: "Yes", False: "No"})

    out["has_name"] = d.name.notna().map({True: "Yes", False: "No"})
    out["visit_number"] = visit
    out["is_repeat_visit"] = (out.visit_number > 1).map({True: "Yes", False: "No"})

    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, index=False)
    print(f"Wrote {len(out):,} rows x {out.shape[1]} cols -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
