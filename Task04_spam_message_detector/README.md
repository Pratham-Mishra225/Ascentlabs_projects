# Spam & Scam Message Detection

## Project overview

This project uses message text to predict whether a message has the label `safe` or `scam`.

**Project type:** Natural language processing · Text classification  
**Main tools:** Python, Pandas, Matplotlib, Scikit-learn, TF-IDF, Linear SVC

## Project structure

```text
Task04_spam_message_detector/
├── data/
│   └── scam_messages.csv
├── notebook/
│   └── spam_detection.ipynb
└── README.md
```

## Dataset

The CSV contains **6,065 messages** and three columns:

| Column | Meaning |
|---|---|
| `message_id` | Message ID |
| `text` | Message content |
| `label` | `safe` or `scam` |

| Label | Messages | Share |
|---|---:|---:|
| Safe | 5,020 | 82.77% |
| Scam | 1,045 | 17.23% |

There are no missing values, blank messages, repeated message texts, or repeated message IDs in this file.

The supplied notes say the dataset combines a public research collection with Indian-style bank, KYC, UPI, courier, and job messages. Full source details, collection dates, and exact label rules are not provided. Some messages marked as scams look like promotions or general unwanted messages, so the label meaning may not be clear in every case.

## What I did

1. Checked missing values, blank messages, repeated text, repeated IDs, and label names.
2. Studied the class balance and message length.
3. Split the data into 80% training data and 20% test data, keeping the class ratio similar.
4. Used TF-IDF with single words and two-word phrases to turn messages into numbers.
5. Compared a majority baseline, Multinomial Naive Bayes, Logistic Regression, and Linear SVC using 5-fold stratified cross-validation.
6. Selected the model using scam F1-score.
7. Evaluated the selected model on the held-out test set.
8. Reviewed false alarms and missed scams and tried a few new example messages.

The text vectorizer is inside the pipeline, so it is fitted only on training data in each cross-validation fold.

## Results

**Selected model: Linear SVC**

| Measure | Test result |
|---|---:|
| Accuracy | 98.85% |
| Scam precision | 98.03% |
| Scam recall | 95.22% |
| Scam F1-score | 96.60% |
| ROC-AUC | 0.992 |
| Average precision | 0.986 |

The test set contains 1,213 messages: 1,004 safe and 209 scam.

- 199 scam messages were correctly found.
- 10 scam messages were missed.
- 4 safe messages were incorrectly marked as scams.
- 1,000 safe messages were correctly identified.

A majority baseline has 82.77% accuracy but finds no scam messages. This is why accuracy alone is not enough for this task.

## How to run

From the master repository folder:

```bash
python -m pip install -r requirements.txt
jupyter lab
```

Open `Task04_spam_message_detector/notebook/spam_detection.ipynb` and run all cells from top to bottom.

## Limits

- The label rules and full data source are not documented.
- A random test split from the same file does not test messages collected later or from a different source.
- Near-duplicate or template-based messages may still make a random split easier than a true future-message test.
- The model reads message text only. It does not check the sender, website, or bank systems.
- Linear SVC does not directly provide a reliable scam probability.
- This is not a finished security product. A person should still check important messages, especially those asking for money, passwords, OTPs, or personal details.
