# Case 3 – One Platform for University Clubs

| File | What it is |
|---|---|
| `test.ipynb` | Notebook: Part 1 cleaning → Part 2 processing → Part 3 explaining (charts + conclusion) |
| `survey_responses_raw.csv` | Original survey data (438 rows) |
| `survey_responses_clean.csv` | After cleaning (424 rows) |
| `survey_processed.csv` | After processing (new columns) – used by the app |
| `app.py` | Streamlit dashboard |
| `requirements.txt` | Python packages needed |

## Run in VS Code
1. Open this folder in VS Code (File → Open Folder).
2. Open a terminal (Terminal → New Terminal) and install the packages:
   ```
   pip install -r requirements.txt
   ```
3. (Optional) Run `test.ipynb` top to bottom – it re-creates the clean and processed CSVs.
4. Start the dashboard:
   ```
   streamlit run app.py
   ```
   It opens at http://localhost:8501
