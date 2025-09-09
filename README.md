# Variable Budget Tracker (Interactive Streamlit App)

This project is an interactive Variable Budget Tracker built with Streamlit. It lets you:
- Upload historical transactions (CSV) or use the sample data.
- Set budget targets per category as absolute amounts or as % of income using sliders/inputs.
- Compare **Actual** expenses vs **Budgeted** by category, with charts and a monthly net-savings line chart.
- Download budget scenarios as JSON.

### Files included
- `app.py` : Streamlit application
- `sample_data.csv` : sample historical transactions (Date, Category, Type, Amount, Notes)
- `requirements.txt` : Python packages (streamlit, pandas, matplotlib)
- `run.bat` / `run.sh` : helper scripts to install requirements and run the app
- `README.md` : this file

### How to run (local)
1. Install Python 3.9+.
2. Extract the ZIP to a folder and open a terminal there.
3. (Optional) create & activate a virtualenv.
4. Run:
   ```bash
   pip install -r requirements.txt
   streamlit run app.py
   ```
5. Streamlit will open in your browser (usually http://localhost:8501). Use the sidebar to upload your CSV or tweak budgets.

### CSV format
CSV must have columns: `Date`, `Category`, `Type`, `Amount`. `Type` should be `Income` or `Expense`. `Date` should parse to a date format (YYYY-MM-DD recommended).