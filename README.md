# Which animals stay longest at the shelter, and why?

An analysis of **72,115 dog and cat stays** at the Austin Animal Center (Texas, USA) between October 2013 and December 2017. The data was cleaned in Python, stored in Google Sheets and visualised in a Looker Studio dashboard.

**[▶ Open the interactive dashboard](https://datastudio.google.com/s/opl7h01q0DA)**

![Overview page](images/01_overview.png)

---

## Key findings

| | Cats | Dogs |
|---|---|---|
| Median length of stay | 5.9 days | 5.1 days |
| Share of stays of 30+ days | 22.5% | 12.0% |
| Median stay when adopted | 25.1 days | 7.2 days |

1. **Most stays are short.** The median stay is 5 days, and 95% of animals leave alive: 44% are adopted, 31% are transferred to partner organisations and 20% go back to their owners.
2. **Getting ready for adoption is the strongest driver.** Cats that were spayed or neutered during their stay stayed a median of **24 days**, compared with **2 days** for cats that were not. Returns to owner take about 2 days; adoption takes weeks.
3. **Foster care is the longest route.** Adoptions through a foster home took a median of **56 days**, compared with 8 days for other adoptions. These are mostly young kittens growing up until they can be adopted.
4. **Some groups do wait longer.** Pit bull–type dogs stay a median of **8 days** (5 for other dogs). Senior cats stay **8 days** (6 for all cats).
5. **Black dogs do not stay longer.** Black cats stay somewhat longer (6.9 vs 5.4 days), a much smaller effect than sterilisation or age.
6. **A long stay is not a bad outcome.** 85% of stays longer than three months ended in adoption.

> These are associations, not causes. For example, adopted animals stay longer partly *because* the shelter prepares them for adoption.

---

## Dashboard

| Page | What it shows |
|---|---|
| **Overview** | Headline numbers, monthly intakes and median stay, how long stays last |
| **Who stays longest?** | Median stay by breed, colour, sex and age |
| **Why?** | Drivers: sterilisation, intake reason, health at intake, pit bull type, colour, name, repeat visits |
| **Outcomes** | How stays end and how long each route takes |
| **Glossary** | How each measure is calculated |
| **About** | Scope, data source, method and caveats |

All pages share the same filters: age group, species, outcome and intake date.

<table>
<tr>
<td><img src="images/02_who.png" alt="Who stays longest?"></td>
<td><img src="images/03_why.png" alt="Why?"></td>
</tr>
<tr>
<td><img src="images/04_outcomes.png" alt="Outcomes"></td>
<td><img src="images/05_glossary.png" alt="Glossary"></td>
</tr>
</table>

---

## Data

- **Source:** Austin Animal Center intake and outcome records, published as open data by the City of Austin. Downloaded from Kaggle: [Austin Animal Center Shelter Intakes and Outcomes](https://www.kaggle.com/datasets/aaronschlegel/austin-animal-center-shelter-intakes-and-outcomes).
- **Unit of analysis:** one *stay*, from intake to outcome. An animal that came back three times counts as three stays.
- **Scope:** dogs and cats only. Wildlife, birds and other species are excluded; they are mostly bats that leave on the same day. 10 records with no outcome are also excluded.
- **Time window:** the dashboard defaults to intakes up to December 2017. The data was collected in April 2018, so animals that arrived in early 2018 and were still in the shelter are missing. Including that period would make stays look shorter than they were.

## Method

1. **Cleaning (Python / pandas)**: [`src/clean.py`](src/clean.py)
   - attaches each animal's name from the outcome records
   - simplifies breed and colour to the first value listed ("Labrador Retriever/Pit Bull Mix" → Labrador Retriever), and groups breeds and colours with fewer than 100 stays as *Other*
   - derives length-of-stay bands, age groups, a *sterilized during stay* flag (intact at intake, spayed/neutered at outcome) and a repeat-visit flag
   - writes one flat table: [`data/processed/shelter_stays.csv`](data/processed/shelter_stays.csv) (74,900 rows × 27 columns)
2. **Google Sheets**: the CSV is imported into a sheet that serves as the dashboard's data source. A second tab holds the [glossary](docs/glossary.csv).
3. **Looker Studio**: calculated fields for the KPIs (median stay, long-stay rate, adoption rate, live release rate, euthanasia rate). The full build notes are in [`docs/dashboard_guide.md`](docs/dashboard_guide.md).

The **median** is used instead of the average throughout. Stay lengths are highly skewed: the median is 5 days, but a few stays last more than a year and pull the average up to 18 days.

## Reproduce

```bash
pip install -r requirements.txt
# download the Kaggle dataset and place aac_intakes_outcomes.csv and aac_outcomes.csv in data/raw/
python src/clean.py
```

## Repository structure

```
├── data/
│   ├── raw/                 # Kaggle files (not committed — see Data)
│   └── processed/
│       └── shelter_stays.csv
├── docs/
│   ├── dashboard_guide.md   # Looker Studio build steps and KPI formulas
│   ├── glossary.csv         # glossary shown on the dashboard
│   └── about.txt            # text of the About page
├── images/                  # dashboard screenshots
├── src/
│   └── clean.py
├── LICENSE
├── requirements.txt
└── README.md
```

## Limitations

- Breed and colour are recorded by shelter staff based on the animal's appearance.
- The data ends in 2018 and may not reflect current shelter practice.
- The analysis compares medians between groups. It does not control for overlapping factors: for example, many unnamed cats are also very young kittens.

## License

The code and documentation in this repository are released under the [MIT License](LICENSE).

The data is not covered by this license. It comes from the Austin Animal Center open data published by the City of Austin, and its use is subject to the original source's terms. `data/processed/shelter_stays.csv` is a cleaned derivative of that data.

---

**Author:** Zehra Tatli · [GitHub](https://github.com/ztatli)
