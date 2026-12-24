# ReviewPulse AI - Customer Review Sentiment Analysis

An end to end Machine Learning project that reads a customer review and tells if it is **Positive**, **Neutral** or **Negative**. It is built with Python, a fine-tuned DistilBERT model, Streamlit and PostgreSQL.

**Live Demo:** https://reviewpulse-ai-p79vgpdpjayawhtx6wd99m.streamlit.app/

![ReviewPulse AI](docs/screenshot.png)

> The app runs on a free server. If nobody has used it for some time, the first load can take a minute.

This project includes:

- Data Cleaning & Preprocessing
- Fine-tuning a DistilBERT Transformer Model
- Model Evaluation (Accuracy, F1 Score, Confusion Matrix)
- Interactive Streamlit Web App
- Saving Predictions in a PostgreSQL Database
- Deployment on Streamlit Community Cloud

## Tech Stack

- Python
- Pandas
- NumPy
- scikit-learn
- NLTK
- PyTorch
- Hugging Face Transformers
- Streamlit
- PostgreSQL (Aiven)
- psycopg2
- Git & GitHub

## Project Structure

```
reviewpulse-ai/
│
├── app.py                      Streamlit app
├── db.py                       Save and read predictions from PostgreSQL
├── styles.py                   App design (CSS)
├── download_models.py          Downloads the trained model on a new server
├── requirements.txt            Python packages
│
├── data/
│   └── reviews.csv             Dataset (review, sentiment)
│
├── src/
│   ├── data_preprocessing.py   Load data and clean text (NLTK)
│   ├── train_transformer.py    Fine-tune DistilBERT
│   ├── predict_transformer.py  Load model and predict one review
│   └── logging_config.py       Logging setup
│
├── docs/
│   └── screenshot.png          App screenshot
│
└── README.md
```

## Project Overview

This project focuses on understanding the feeling behind a customer review, such as:

- Is the customer happy, neutral or unhappy?
- How sure is the model about its answer?
- What is the probability of each class?
- Which reviews were checked before? (saved in the database)

## Dataset

- Customer reviews with a sentiment label: Positive, Neutral or Negative.
- 1,504 rows in the raw file. After removing empty and duplicate reviews, 1,456 reviews were used.
- The three classes are almost equal in size.

## Machine Learning

The model training includes:

- Removing empty and duplicate reviews
- Light text cleaning (HTML tags and links removed)
- Splitting the data into train (1,047), validation (117) and test (292) sets
- Fine-tuning `distilbert-base-uncased` for 3 classes
- Early stopping to avoid overfitting
- Saving the model and the label encoder

Training settings:

| Setting | Value |
|---|---|
| Epochs | 3 |
| Batch size | 16 |
| Learning rate | 2e-5 |
| Max length | 64 tokens |
| Training time | About 9 minutes on a laptop CPU |

## Results

The model was tested on 292 reviews that it never saw during training.

| Metric | Score |
|---|---|
| Accuracy | 96.2% |
| F1 Score | 0.962 |

Confusion matrix:

| | Predicted Negative | Predicted Neutral | Predicted Positive |
|---|---|---|---|
| **Actual Negative** | 95 | 1 | 1 |
| **Actual Neutral** | 0 | 95 | 3 |
| **Actual Positive** | 3 | 3 | 91 |

Classification report:

| Class | Precision | Recall | F1 Score | Reviews |
|---|---|---|---|---|
| Negative | 0.97 | 0.98 | 0.97 | 97 |
| Neutral | 0.96 | 0.97 | 0.96 | 98 |
| Positive | 0.96 | 0.94 | 0.95 | 97 |
| **Overall accuracy** | | | **0.96** | **292** |

The dataset is small and clean, so the score on real world reviews can be lower.

## Web App Features

- Type or paste a customer review (English reviews work best)
- Prediction with a confidence score
- Probability bars for Positive, Neutral and Negative
- Sample reviews to try with one click
- Recent predictions in the sidebar
- Saved predictions from the database shown inside the app
- The app keeps working even if the database is not reachable

## Database

Every prediction is saved in a PostgreSQL database hosted on Aiven.

- Connection uses SSL
- The `prediction` table is created automatically on the first run
- Saved columns: review, sentiment, probability of each class, time

## Deployment

- Code is on GitHub
- App is hosted on Streamlit Community Cloud
- The trained model (268 MB) is too big for GitHub, so it is stored on Google Drive and downloaded when the app starts on a new server
- Database password and certificate are kept in Streamlit Secrets, not in the code
- requirements.txt points to the CPU-only PyTorch index, to keep the install small on the free server

## Key Learnings

- Fine-tuning a transformer is possible on a normal laptop CPU for a small dataset.
- Splitting data into train, validation and test sets gives an honest score.
- Free MySQL was no longer available on Aiven, so the database was moved to PostgreSQL.
- Secrets like passwords must never go to GitHub.
- A good app should not crash when the database is down.

## Future Improvements

- Support more languages with a multilingual model
- Compare with a simple model like TF-IDF + Logistic Regression
- Add unit tests
- Let users mark a prediction as wrong, to collect better data

## How to Run the Project

1. Create and activate a virtual environment

```
python -m venv venv
venv\Scripts\activate.bat
```

On Mac or Linux use `source venv/bin/activate`.

2. Install the packages

```
pip install -r requirements.txt
```

3. Train the model

```
python src\train_transformer.py --max-length 64
```

4. Add the database details in `.streamlit/secrets.toml`

```
[connections.postgres]
host = "your-host"
port = 12345
database = "defaultdb"
username = "avnadmin"
password = "your-password"
ssl_ca = """-----BEGIN CERTIFICATE-----
...
-----END CERTIFICATE-----
"""
```

5. Run the app

```
streamlit run app.py
```

If the database details are missing, the app still gives predictions but does not save them.

## 👨‍💻 Author

**Abhay Marwade**

Aspiring Data Analyst | Data Science & AI Enthusiast

- GitHub: https://github.com/ABHAYMARWADE2004
- LinkedIn: https://www.linkedin.com/in/abhay-marwade-681108295