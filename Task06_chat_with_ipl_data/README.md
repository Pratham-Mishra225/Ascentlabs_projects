# IPL Insights — Chat With Your IPL Data

A simple Gemini-powered chatbot that answers natural-language questions about the IPL match dataset. It includes a clean Streamlit interface.

## What it does

Ask questions such as:

- Which team won the most matches in 2023?
- What was the highest first-innings score?
- Which player received the most Player of the Match awards?
- Which venues hosted the most matches?
- How did the number of matches change across seasons?

Gemini reads the supplied CSV and writes an answer. The app does not build a custom Pandas query engine and does not run code written by the model.

## Project structure

```text
Task06_chat_with_ipl_data/
│
├── data/
│   └── ipl_matches.csv
│
├── notebook/
│   └── Bonus_Starter.ipynb
│
├── tests/
│   └── test_ipl_chat.py
│
├── .streamlit/
│   └── config.toml
│
├── app.py
├── ipl_chat.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Dataset

The supplied CSV has:

- **1,243 match records**
- **20 columns**
- Seasons from **2008 to 2026**
- Team, venue, toss, innings score, result, winner, and player-of-the-match fields

The original source and collection method for this CSV are not documented here. Answers should be understood as analysis of this supplied file, not as an official IPL record.

## How the app works

1. The app reads the local CSV path.
2. It uploads the CSV to the Gemini Files API with the `text/csv` MIME type.
3. The user asks a question in the Streamlit chat.
4. The app sends the question, recent chat history, and uploaded file to Gemini.
5. Gemini writes a natural-language answer.

The file is uploaded once for each chatbot session and reused for the following questions. The app uploads it again after 45 hours if the session is still open. Google stores Gemini Files API uploads temporarily; current documentation says uploaded files are automatically deleted after 48 hours.

## Setup

Use Python 3.10 or newer.

### 1. Open this project folder

```powershell
cd Task06_chat_with_ipl_data
```

### 2. Create and activate a virtual environment

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Add your Gemini API key

Copy `.env.example` to a new file named `.env` in this project folder.

```env
GEMINI_API_KEY=your_actual_api_key
GEMINI_MODEL=gemini-3.8-flash
```

Get an API key from [Google AI Studio](https://aistudio.google.com/app/apikey).

The app also checks `notebook/.env` to support the earlier project layout. Never commit a real `.env` file or share your API key.

### 5. Start the app

```powershell
python -m streamlit run app.py
```

Streamlit will open the chat interface in your browser.

## Run the tests

```powershell
python -m pytest -q
```

The tests use a fake Gemini client. They check the project logic without sending a live API request or using your API key.

## ScreenShots
![alt text](image.png)

## Technology

- Python
- Google Gemini API (`google-genai`)
- Gemini Files API
- Streamlit
- python-dotenv
- Python standard library for basic CSV information

## Important limitations

- Gemini is an AI model. It can make mistakes when counting rows, comparing teams, or ranking players.
- The app sends the dataset to Google's Gemini API. Do not use this design for private or sensitive datasets without reviewing the data-sharing rules.
- The Files API stores uploads temporarily, not permanently.
- Exact statistics should be checked against the original CSV before they are used in a report.
- The chatbot cannot answer questions that need information missing from the dataset.
- A live Gemini API call was not tested as part of the local project checks because no API key was provided to the build environment.

## Main files

- `app.py` — Streamlit user interface
- `ipl_chat.py` — simple Gemini file upload and chat logic
- `notebook/Bonus_Starter.ipynb` — short notebook walkthrough
- `tests/test_ipl_chat.py` — automated tests
