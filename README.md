# UV Index Prediction

Desktop app that predicts the UV index for Banja Luka, Mostar, Tuzla, Zenica, and Sarajevo (next 1–10 days) and compares it with the live value from Visual Crossing.

## Setup

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install flask flask-cors pandas numpy scikit-learn joblib requests openpyxl
```

The scripts read `data/data_2024-06-13_2025-06-13.xlsx`. The folder currently has the same data as a CSV, so save it as that Excel file before you continue.

Put your Visual Crossing API key in `API_KEY` in `backend/app.py`.

## Run

All commands from the project root.

Train the model once (creates `backend/model/` if needed, then the `.pkl` files):

```powershell
mkdir backend\model
python backend/train.py
```

Start the API:

```powershell
python backend/app.py
```

In a second terminal, start the window:

```powershell
python frontend/ui.py
```

Choose a city, enter 1–10 days, and click **Predvidi UV Indeks**. The table shows the date, predicted UV, actual UV, the difference, and a recommendation. Double-click a row for a longer tip.
