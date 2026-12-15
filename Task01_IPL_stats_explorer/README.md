# IPL Stats Explorer

## Project overview

This project explores IPL match records with Python. It uses data cleaning, summary tables, and charts to study team wins, match scores, venues, season results, Player of the Match awards, and toss outcomes.

**Project type:** Exploratory data analysis (EDA)  
**Main tools:** Python, Pandas, Matplotlib, Seaborn

## Project structure

```text
Task01_IPL_stats_explorer/
├── data/
│   └── ipl_matches.csv
├── notebook/
│   └── ipl_stats_explorer.ipynb
└── README.md
```

## Dataset

The supplied CSV contains **1,243 matches** and **20 columns**. Its dates run from **18 April 2008 to 31 May 2026**. There are 1,243 unique match IDs and 1,234 matches with a recorded winner.

The columns include season, date, teams, venue, toss result, innings scores, match winner, winning margin, and Player of the Match.

The original source and collection method are not stated in the supplied files. Team and venue names are also standardised under later names. The analysis has not been independently checked against an official match database.

## What I did

1. Loaded the CSV and checked its size, columns, data types, and match IDs.
2. Changed the date and selected score/margin columns to suitable data types.
3. Checked missing values and kept unknown results as missing.
4. Used the IQR method to find unusual innings scores. I kept these values because unusual scores can still be valid match results.
5. Compared team win totals and average first-innings scores by season.
6. Compared venues with at least 10 matches.
7. Compared each season's most-winning team with its final winner.
8. Counted Player of the Match awards and checked whether the toss winner also won the match.

## Main findings in this file

- Mumbai Indians have the most recorded wins in the supplied file, with **157**. Team-name standardisation means this is not a clean comparison of every franchise under its original name.
- The average first-innings score rose from **160.97 runs in 2008** to **193.03 runs in 2026**. The rise was not steady each year.
- Dharamsala has the highest average first-innings score among venues with at least 10 matches: **191.21 runs across 19 matches**.
- In **14 of 19 seasons**, the team with the most match wins also won the final.
- AB de Villiers has the most Player of the Match awards in this file, with **25**.
- The toss winner also won **51.4%** of matches with a recorded winner.

These are descriptions of the supplied file. They do not prove that one factor caused a team to win.

## How to run

From the master repository folder:

```bash
python -m pip install -r requirements.txt
jupyter lab
```

Open `Task01_IPL_stats_explorer/notebook/ipl_stats_explorer.ipynb` and run all cells from top to bottom.

The notebook searches for the data file inside the project, so the folder names should stay unchanged.

## Limits

- The source and collection method are not documented.
- Team-name changes are combined under later names, which affects historical team totals.
- Some matches have no result or missing second-innings details. These are not guessed or filled.
- Scores, venue averages, and toss results are descriptive. The notebook does not test all the reasons behind match outcomes.
