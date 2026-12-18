# Ascent Labs – Data Science & Machine Learning Portfolio

This repository brings together five core data analysis and machine learning projects, plus one bonus Generative AI project. Each project has its own dataset, notebook, and README.

The work covers exploratory data analysis, classification, regression, text classification, and natural-language questions over a dataset.

## Portfolio documentation website

Open [docs/index.html](docs/index.html) for the complete interactive portfolio documentation covering all six projects, verified metrics, repository structure, and Windows PowerShell setup instructions.

## Project list

| # | Project | Main skill | Dataset size | Main result |
|---|---|---|---:|---|
| 1 | [IPL Stats Explorer](Task01_IPL_stats_explorer/README.md) | Data cleaning and EDA | 1,243 matches | Studies team wins, run trends, venues, season results, and toss outcomes |
| 2 | [Iris Species Classification](Task02_flower_species_classifier/README.md) | Multiclass classification | 150 rows; 149 after duplicate removal | Logistic Regression reached 0.933 test macro F1 |
| 3 | [Used Car Price Prediction](Task03_car_price_predictor/README.md) | Regression and model comparison | 2,400 cars | Random Forest reached ₹96,128 test MAE |
| 4 | [Spam & Scam Message Detection](Task04_spam_message_detector/README.md) | Text classification with TF-IDF | 6,065 messages | Linear SVC reached 0.966 scam F1 on the test set |
| 5 | [Student Placement Prediction](Task05_placement_predictor/README.md) | Binary classification | 1,500 student records | Logistic Regression reached 0.896 test ROC-AUC |
| 6 | [Chat With Your IPL Data](Task06_chat_with_ipl_data/README.md) | Gemini API + Pandas query engine | 1,243 match records | Turns questions into checked Pandas queries and explains the results |

The results above come from the notebooks or automated checks in this repository. The bonus chat project needs a Gemini API key for live questions. Each project README explains how it works and what its limits are.

## Repository structure

```text
AscentLabs_Tasks/
│
├── Task01_IPL_stats_explorer/
│   ├── data/
│   ├── notebook/
│   └── README.md
│
├── Task02_flower_species_classifier/
│   ├── data/
│   ├── notebook/
│   └── README.md
│
├── Task03_car_price_predictor/
│   ├── data/
│   ├── notebook/
│   └── README.md
│
├── Task04_spam_message_detector/
│   ├── data/
│   ├── notebook/
│   └── README.md
│
├── Task05_placement_predictor/
│   ├── data/
│   ├── notebook/
│   └── README.md
│
├── Task06_chat_with_ipl_data/
│   ├── data/
│   ├── notebook/
│   ├── tests/
│   ├── ipl_chat.py
│   └── README.md
│
├── docs/
│   ├── index.html
│   ├── styles.css
│   └── script.js
├── requirements.txt
├── .gitignore
└── README.md
```

## Portfolio review

See [PORTFOLIO_REVIEW.md](PORTFOLIO_REVIEW.md) for the project-by-project assessment, remaining limitations, and validation details.

## Setup

Use Python 3.10 or newer.

Create and activate a virtual environment:

```bash
python -m venv .venv
```

**Windows**

```bash
.venv\Scripts\activate
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

Install the shared libraries:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Start JupyterLab from the master repository folder:

```bash
jupyter lab
```

Open the notebook for the project you want to run. Run its cells from top to bottom. The notebooks search for their own CSV file, so keep the project folders and file names unchanged. The bonus chat project also needs a Gemini API key; follow the key setup steps in its README. Do not put the key in a notebook or commit it to GitHub.

## Tools used

- **Python** – main programming language
- **Pandas and NumPy** – data loading, cleaning, and analysis
- **Matplotlib and Seaborn** – charts
- **Scikit-learn** – preprocessing, model training, cross-validation, and evaluation
- **Jupyter Notebook / JupyterLab** – analysis and project reports
- **Google Gemini API** – natural-language question planning and result explanations in the bonus project

## Notes about the data

The data source is not fully documented for four projects:

- The IPL, used-car, and placement files do not state their original source or collection method.
- The spam/scam file has a short description of its contents, but not full collection dates or label rules.
- The Iris file is a local copy of the dataset distributed with scikit-learn.

For this reason, the reported scores should be read as results on the supplied files, not proof of performance on all real-world data. The notebooks and project READMEs state these limits.

## Reproducibility

- Random states are fixed where a random split or shuffled cross-validation is used.
- Data preparation is placed inside scikit-learn pipelines where needed.
- Model selection is based on cross-validation on training data where the project uses model comparison.
- A held-out test set is used for final evaluation in the machine learning projects.
- No model is claimed to be a production-ready service.

## Portfolio focus

Together, these projects show a range of beginner-to-intermediate data science and Generative AI skills: cleaning tabular data, exploring patterns, creating visualisations, preparing features, comparing machine learning models, evaluating errors, building a safe natural-language-to-Pandas flow, and explaining limitations.

The Iris project is a classic learning example. The other projects use the supplied task datasets, whose full provenance is not available in the repository. These projects should be presented with that limitation clearly stated.
