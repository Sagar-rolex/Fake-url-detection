# URL Shield

URL Shield is an academic fake URL detection project. It evaluates URL characteristics using a rule-based detector and a trained Decision Tree classifier, then combines their predictions into an overall risk assessment.

## Features

- Rule-Based and Decision Tree predictions with risk scores, reasons, and confidence scores.
- Overall assessment with legitimate, phishing, and caution outcomes.
- User registration, login, logout, and password visibility controls.
- Account-specific scan history stored in MySQL.
- Research notebooks and model evaluation results.

## Technology

- Frontend: HTML, CSS, and JavaScript
- Backend: Python 3.13 and Flask
- Machine learning: scikit-learn, pandas, and joblib
- Database: MySQL or MySQL-compatible TiDB Cloud

## Run locally on Windows

1. Clone the repository and install the dependencies in a virtual environment.

   ```powershell
   git clone https://github.com/Sagar-rolex/Fake-url-detection.git
   cd Fake-url-detection
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   Copy-Item .env.example .env
   ```

2. Start your MySQL server. Run `database/schema.sql` in MySQL Workbench to create the `urlshield` database and its tables.

3. Set your database credentials in `.env`. Generate a session signing key using the following command and paste the generated value into the `URLSHIELD_SECRET_KEY` variable in `.env`.

   ```powershell
   .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
   ```

4. Start the application.

   ```powershell
   .\.venv\Scripts\python.exe app.py
   ```

5. Open [http://127.0.0.1:5000](http://127.0.0.1:5000), create an account, and scan a URL.

## Research data

The research dataset is **LegitPhish Dataset**, version 2, by Rachana Potpelwar, Uday Kulkarni, and Jaishri Waghmare (2025), licensed under CC BY 4.0. [Dataset and DOI](https://doi.org/10.17632/hx4m73v2sf.2).

To reproduce the research, download the source CSV into `dataset/LegitPhish.csv` and run the analysis and training notebooks in `ml/`. The `random_forest/` directory contains the earlier Random Forest experiments. Raw URL-bearing datasets and prediction exports are generated locally from the source dataset.

The trained Decision Tree model and feature configuration are included in `ml/`, so the scanner can run without downloading the training dataset.

## Deployment

The Flask entry point is `app.py`. For Vercel, configure `URLSHIELD_SECRET_KEY` and hosted MySQL or TiDB Cloud database credentials in the project's environment variables. The deployed app serves its frontend and API from the same origin.

URL Shield is a research prototype. Its predictions do not guarantee that a URL is safe.
