# PAI_Individual_Task2

This repository contains an item-association explorer built from a supermarket transactions dataset.

**Files added**
- `app.py` — Streamlit UI to explore item associations interactively.
- `requirements.txt` — minimal Python dependencies.

**Quick start**

1. Create and activate a virtual environment (recommended):

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the Streamlit app:

```bash
streamlit run app.py
```

The app allows you to use the included `Supermarket_dataset_PAI.csv` or upload your own CSV in the same vertical format (columns include `Member_number`, `Date`, `itemDescription`). Use the sidebar to pick an item, view top associations, run BFS/DFS, and inspect co-purchase frequencies.
