# Student Placement Prediction

## Project overview

This project studies student records and predicts the `placed` label using academic and work-related information.

**Project type:** Binary classification  
**Main tools:** Python, Pandas, NumPy, Matplotlib, Scikit-learn

## Project structure

```text
Task05_placement_predictor/
├── data/
│   └── placement_profiles.csv
├── notebook/
│   └── placement_prediction_analysis.ipynb
└── README.md
```

## Dataset

The CSV contains **1,500 rows** and 9 columns. The target is `placed`:

- `Yes`: placed
- `No`: not placed

There are 921 placed records (61.4%) and 579 not-placed records (38.6%). The `communication_score` column has 49 missing values (3.27%). There are no duplicate rows or duplicate student IDs.

The supplied files do not state where the student records came from or how they were collected. Do not describe this as verified data from a real college.

## What I did

1. Checked row counts, data types, missing values, duplicate IDs, and basic value ranges.
2. Explored placement rates by CGPA, internships, projects, backlogs, branch, and hostel status.
3. Removed `student_id` because it is only an identifier.
4. Left `hostel_resident` out of the final model because it is personal background information and the two groups have similar rates in this file.
5. Split the data into 80% training data and 20% test data using stratified sampling.
6. Built preprocessing pipelines for missing values, scaling, and one-hot encoding.
7. Compared Logistic Regression, Random Forest, Extra Trees, and Gradient Boosting with 5-fold stratified cross-validation.
8. Selected Logistic Regression using mean cross-validation ROC-AUC.
9. Evaluated the selected model on the held-out test set and checked permutation importance.

## Results

**Selected model: Logistic Regression**

| Measure | Result |
|---|---:|
| Mean 5-fold CV ROC-AUC | 0.895 |
| Test accuracy | 81.3% |
| Test precision | 83.7% |
| Test recall | 86.4% |
| Test F1-score | 85.0% |
| Test ROC-AUC | 0.896 |
| Brier score | 0.126 |

The test set contains 300 records. A majority-class baseline has 61.3% accuracy and 0.500 ROC-AUC.

Permutation importance showed that CGPA, communication score, and internships were the strongest signals for the selected model in this test split. This does not prove that these features cause placement.

## How to run

From the master repository folder:

```bash
python -m pip install -r requirements.txt
jupyter lab
```

Open `Task05_placement_predictor/notebook/placement_prediction_analysis.ipynb` and run all cells from top to bottom.

## Limits

- The data source and collection method are not documented.
- The dataset has only 1,500 records and may not represent another college or placement season.
- It does not include interview performance, technical skills, job market conditions, company type, salary, or job role.
- The test scores come from one random split and may change with another sample.
- The probability is a model estimate, not a guarantee of placement.
- This model should not be used to reject students or limit placement opportunities.
