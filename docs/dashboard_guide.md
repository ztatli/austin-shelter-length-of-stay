# Dashboard build guide — Looker Studio

Data source: Google Sheet `shelter_stays`, tab `stays`. The sheet is built by `src/clean.py` from `data/processed/shelter_stays.csv`.

---

## 1. Connect the data source

1. Go to https://lookerstudio.google.com and choose **Create → Report**.
2. In **Add data to report**, pick **Google Sheets → shelter_stays → stays**.
   Leave **Use first row as headers** ticked and click **Add**.
3. Click **Resource → Manage added data sources → Edit**, then check the field types:

| Field | Type | Default aggregation |
|---|---|---|
| intake_date, outcome_date | Date | – |
| los_days | Number | **Median** |
| age_at_intake_years | Number | Median |
| intake_year, intake_month, visit_number | Number | None (used as dimensions) |
| everything else | Text | – |

## 2. Calculated fields

Add each one with **Add a field** in the data source editor. These are the KPIs the Glossary explains.

| Field name | Formula |
|---|---|
| `Stays` | `COUNT(stay_id)` |
| `Unique animals` | `COUNT_DISTINCT(animal_id)` |
| `Median LOS (days)` | `MEDIAN(los_days)` |
| `Average LOS (days)` | `AVG(los_days)` |
| `Long-stay rate` | `SUM(CASE WHEN long_stay = "Yes" THEN 1 ELSE 0 END) / COUNT(stay_id)` |
| `Adoption rate` | `SUM(CASE WHEN outcome_type = "Adoption" THEN 1 ELSE 0 END) / COUNT(stay_id)` |
| `Live release rate` | `SUM(CASE WHEN outcome_type IN ("Adoption", "Return to Owner", "Transfer") THEN 1 ELSE 0 END) / COUNT(stay_id)` |
| `Euthanasia rate` | `SUM(CASE WHEN outcome_type = "Euthanasia" THEN 1 ELSE 0 END) / COUNT(stay_id)` |

Format all four rate fields as **Percent**. Format the two LOS fields as **Number** with 1 decimal place.

## 3. Global setup

- **Theme and layout → Theme:** use a calm, neutral theme. Pick one accent colour for Dog and one for Cat and use the same two colours on every page.
- On every analysis page, put this **filter control bar** at the top: `animal_type`, `outcome_type`, a **Date range control** on `intake_date`, and `age_group`.
  To show the same controls on every page, right-click a control and choose **Make report-level**.
- **Page navigation:** use left navigation (*Theme and layout → Navigation type → Left*).

## 4. Pages

### Page 1 — Overview
- **Scorecards:** Stays · Unique animals · Median LOS (days) · Long-stay rate · Adoption rate · Live release rate
- **Time series:** dimension `intake_date` set to **Year Month**; metrics `Stays` (bars) and `Median LOS (days)` (line, right axis)
- **Bar chart:** dimension `los_bucket`, breakdown `animal_type`, metric `Stays`, sorted by `los_bucket` ascending
- **Text box (one line):** *"Median is used because a few stays last over a year. See the Glossary."*

### Page 2 — Who stays longest?
- **Bar chart:** `age_group` × `Median LOS (days)`, breakdown `animal_type`
- **Bar chart (dogs):** `primary_breed` × `Median LOS (days)`, sorted descending; chart filter `animal_type = Dog`
- **Bar chart:** `primary_color` × `Median LOS (days)`, breakdown `animal_type`
- **Table with heatmap:** dimension `primary_breed`; metrics `Stays`, `Median LOS (days)`, `Long-stay rate`, `Adoption rate`
- **Bar chart:** `sex` × `Median LOS (days)`

### Page 3 — Why? (drivers)
Show each driver as a small bar chart of `Median LOS (days)` with breakdown `animal_type`:
- `sterilized_in_shelter` ← the strongest driver; make this chart larger
- `intake_type`
- `intake_condition`
- `is_pit_bull` (chart filter `animal_type = Dog`)
- `is_black`
- `has_name`
- `is_repeat_visit`

Add a **text box** to this page:
> These are associations, not causes. Unnamed cats leave fast mainly because most are young kittens transferred to partners on day one. The name itself does not speed up the exit. Filter **outcome_type = Adoption** to compare animals that went through the same process.

### Page 4 — Outcomes
- **Bar chart:** `outcome_type` × `Median LOS (days)`, breakdown `animal_type`
- **100% stacked bar:** dimension `los_bucket`, breakdown `outcome_type`, metric `Stays`
- **Table:** `outcome_type`, `outcome_subtype`, `Stays`, `Median LOS (days)`

### Page 5 — Glossary
Paste the Glossary section below into a text box, or into a table built from a separate `glossary` sheet tab.

### Page 6 — About
Paste the About section below into a text box.

---

## Glossary (text for the dashboard)

**Stay** — One period an animal spent in the shelter, from intake to outcome. An animal that came back three times counts as three stays.

**Stays** — Number of stays in the current selection. `COUNT(stay_id)`

**Unique animals** — Number of distinct animals. `COUNT_DISTINCT(animal_id)`

**Length of stay (LOS)** — Outcome date-time minus intake date-time, in days, including fractions of a day. `los_days`

**Median LOS** — The middle length of stay: half of the stays were shorter, half were longer. We use the median instead of the average because a few stays last more than a year and pull the average up. `MEDIAN(los_days)`

**Average LOS** — Shown for reference only. `AVG(los_days)`

**Long stay** — A stay of 30 days or more.

**Long-stay rate** — Share of stays that were long stays. `long stays / all stays`

**Adoption rate** — Share of stays that ended in adoption. `adoptions / all stays`

**Live release rate** — Share of stays that ended alive: adoption, return to owner or transfer to a partner organisation. `(adoptions + returns to owner + transfers) / all stays`

**Euthanasia rate** — Share of stays that ended in euthanasia. `euthanasias / all stays`

**LOS bucket** — Length of stay grouped as < 1 day, 1–6 days, 1–4 weeks, 1–3 months, 3+ months.

**Age group** — Age at intake: Baby (< 6 months), Young (6 months – 2 years), Adult (2–7 years), Senior (7+ years).

**Sterilized in shelter** — The animal arrived intact and left spayed or neutered, meaning it had surgery during the stay.

**Primary breed / colour** — The first breed or colour listed in the record. "Labrador Retriever/Pit Bull Mix" becomes "Labrador Retriever", and "Black Tabby/White" becomes "Black". Only the 15 most common breeds and the 10 most common colours per species, each with at least 100 stays, are named; the rest are grouped as "Other".

**Pit bull** — The breed text contains "Pit Bull", in any position.

**Has name** — The animal had a name in the outcome record.

**Repeat visit** — The animal's second or later stay at the shelter.

---

## About (text for the dashboard)

**Which animals stay longest at the shelter, and why?**

This dashboard looks at **74,900 stays of dogs and cats** at the Austin Animal Center (Texas, USA), one of the largest no-kill municipal shelters in the United States. It covers intakes from **October 2013 to March 2018**.

Each stay is measured from the moment the animal arrived to the moment it left. Stays are compared by species, age, breed, colour, sex, intake reason, health at intake and how the stay ended.

**Key findings**
- The typical stay is short: a median of **5 days** (5.1). About **1 in 5 cats** and **1 in 8 dogs** stay 30 days or more.
- The strongest driver is **getting ready for adoption**. Cats that were spayed or neutered in the shelter stayed a median of **23 days**, compared with **2 days** for cats that were not. Adopted cats stayed a median of **24 days**.
- **Pit bull–type dogs** (8 days vs 5) and **senior cats** (8 days) stay longer.
- **Black dogs do not stay longer**. Black cats stay only slightly longer (6.5 vs 5.3 days).

**Data and method**
- Source: Austin Animal Center intake and outcome records, published as open data by the City of Austin and shared on Kaggle ("Austin Animal Center Shelter Intakes and Outcomes", aaronschlegel).
- Cleaning in Python (`src/clean.py`), then Google Sheets, then Looker Studio.
- Excluded: wildlife, birds and other species (mostly same-day bats) and 10 records with no outcome.

**Caveats**
- These are associations, not causes. For example, animals that will be adopted stay longer partly *because* the shelter prepares them for adoption.
- Animals still in the shelter when the data was collected (April 2018) are not included, so stays that began in early 2018 look shorter than they were.
- Breed and colour are recorded by shelter staff based on appearance.
- The data ends in 2018 and may not reflect current shelter practice.

**Author:** *[your name] · [GitHub link]*
