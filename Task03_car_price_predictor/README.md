# Used Car Price Prediction

## Project overview

This project estimates the listed price of a used car from details such as its brand, model, year, kilometres driven, engine size, and mileage.

**Project type:** Regression  
**Main tools:** Python, Pandas, NumPy, Matplotlib, Seaborn, Scikit-learn

## Project structure

```text
Task03_car_price_predictor/
├── data/
│   └── used_cars.csv
├── notebook/
│   └── car_price_prediction.ipynb
└── README.md
```

## Dataset

The CSV contains **2,400 car records** and 13 columns. The target is `price_inr`, which stores the listed price in rupees.

Missing values were found in:

| Column | Missing rows |
|---|---:|
| `owners` | 51 |
| `horsepower` | 126 |
| `mileage_kmpl` | 169 |

There are no duplicate rows or duplicate car IDs.

The supplied file does not state its original source, collection date, or collection method. The results should not be described as live or verified market prices.

## What I did

1. Checked the dataset size, column types, missing values, and duplicate records.
2. Explored price distribution and how price changes across years, kilometres driven, and brands.
3. Removed `car_id` from the model inputs because it is only an identifier.
4. Filled missing numeric values with the median and missing text values with the most common value.
5. Used one-hot encoding for text columns. All preparation steps are inside a pipeline.
6. Split the data into 80% training data and 20% test data.
7. Compared a median baseline, Linear Regression, and Random Forest using 5-fold cross-validation on the training data.
8. Selected the model using cross-validation MAE, then evaluated it on the held-out test set.
9. Reviewed prediction errors and permutation importance.

The test set was not used to choose the model.

## Results

**Selected model: Random Forest**

### Training cross-validation

| Model | Mean CV MAE |
|---|---:|
| Random Forest | ₹98,724 |
| Linear Regression | ₹191,791 |
| Median baseline | ₹418,294 |

### Held-out test set

| Measure | Result |
|---|---:|
| MAE | ₹96,128 |
| RMSE | ₹193,443 |
| R² | 0.939 |
| Test records | 480 |

The MAE means that the model's prediction differed from the listed price by about ₹96,128 on average in this test split. It does not mean that every prediction is this close.

## How to run

From the master repository folder:

```bash
python -m pip install -r requirements.txt
jupyter lab
```

Open `Task03_car_price_predictor/notebook/car_price_prediction.ipynb` and run all cells from top to bottom.

## Limits

- The source and collection date of the data are not provided.
- A random split checks performance on records from the same file. It does not show how the model handles future listings.
- Car condition, accident history, service records, city, and seller details are missing.
- The model is not a professional vehicle valuation tool and should not be used as a live price quote.
