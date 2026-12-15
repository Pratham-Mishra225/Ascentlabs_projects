# Iris Species Classification

## Project overview

This project uses four flower measurements to classify an Iris flower into one of three species.

**Project type:** Supervised machine learning · Multiclass classification  
**Main tools:** Python, Pandas, Matplotlib, Seaborn, Scikit-learn

## Project structure

```text
Task02_flower_species_classifier/
├── data/
│   └── iris.csv
├── notebook/
│   └── iris_species_classification.ipynb
└── README.md
```

## Dataset

The CSV is a local copy of the Iris dataset distributed with scikit-learn. It has:

- **150 rows** before cleaning
- Four measurements: sepal length, sepal width, petal length, and petal width
- Three target classes: setosa, versicolor, and virginica
- No missing values
- One exact duplicate record

The notebook removes the exact duplicate before splitting the data, leaving **149 unique rows** for modelling. It uses the four measurements as inputs and `species` as the target.

## What I did

1. Loaded the local CSV file and checked its columns, data types, missing values, and class counts.
2. Removed the one exact repeated record before the train/test split.
3. Used charts and summary tables to study the measurements.
4. Split the data into 80% training data and 20% test data, keeping the class ratio similar.
5. Compared a majority-class baseline, Logistic Regression, and K-Nearest Neighbors with 5-fold cross-validation on the training set.
6. Selected the model using mean cross-validation macro F1.
7. Evaluated the selected model on the held-out test set.
8. Reviewed the wrong predictions and used permutation importance to study model behaviour.

Scaling is inside the model pipeline, so each cross-validation fold learns its own scaling values from its training portion.

## Results

**Selected model: Logistic Regression**

| Measure | Result |
|---|---:|
| 5-fold cross-validation macro F1 | 0.963 |
| Held-out test accuracy | 93.3% |
| Held-out test macro F1 | 0.933 |
| Test observations | 30 |
| Test mistakes | 2 |

The test set contains 10 examples from each species. Both test mistakes were between versicolor and virginica.

## How to run

From the master repository folder:

```bash
python -m pip install -r requirements.txt
jupyter lab
```

Open `Task02_flower_species_classifier/notebook/iris_species_classification.ipynb` and run all cells from top to bottom.

## Limits

- Iris is a small, clean, well-known teaching dataset.
- The final test set has only 30 records, so one or two different predictions can change the reported score.
- No separate external dataset was used.
- The result is a learning exercise. It does not show how the model would perform on real field measurements.
