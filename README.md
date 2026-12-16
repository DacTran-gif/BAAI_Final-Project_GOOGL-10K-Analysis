# Alphabet (GOOGL) Form 10-K Textual Analysis (FY2021–FY2025)

An NLP analysis pipeline tracking topic evolution and year-over-year disclosure changes across Alphabet Inc.'s Form 10-K annual reports from FY2021 to FY2025.

## Project Structure

- `Maxwell Tran_Data.py` — Downloads Alphabet Inc. Form 10-K filings (`GOOGL_2021.htm` to `GOOGL_2025.htm`) from SEC EDGAR.
- `G15460781_MaxwellTranDangMinhDac_Project.py` — Parses the 10-K filings (paragraphs with >= 30 words), performs TF-IDF + K-Means topic clustering (`k = 8`, plus comparison with `k = 6, 10`), measures year-over-year paragraph similarity via cosine similarity (`Same >= 0.9`, `Revised >= 0.5`, `New < 0.5`), clusters changed disclosures into 5 themes, runs threshold sensitivity checks, and outputs `GOOGL_changed_themes.csv`.
- `GOOGL_changed_themes.py` — Generates publication-ready charts (`.png` and `.pdf`) in `charts/` from `GOOGL_changed_themes.csv`.
- `GOOGL_2021.htm` – `GOOGL_2025.htm` — Raw SEC EDGAR Form 10-K HTML/iXBRL filings for FY2021–FY2025.
- `GOOGL_changed_themes.csv` — Extracted `Revised` and `New` paragraphs with assigned topics, similarity scores, and themes.
- `GOOGL.xlsx` — Supplementary spreadsheet workbook.
- `charts/` — Output figures (`Figure_1_Topic_Shares` through `Figure_4_Threshold_Sensitivity`).

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

Run the scripts in order from the repository root:

1. **(Optional) Re-download SEC 10-K filings** (already included in the repository):
   ```bash
   python "Maxwell Tran_Data.py"
   ```
2. **Run topic modeling, similarity tracking, and theme clustering**:
   ```bash
   python G15460781_MaxwellTranDangMinhDac_Project.py
   ```
3. **Generate figures**:
   ```bash
   python GOOGL_changed_themes.py
   ```

## Generated Charts

- `charts/Figure_1_Topic_Shares.png` / `.pdf` — Topic share heatmap across FY2021–FY2025.
- `charts/Figure_2_Paragraph_Change_Status.png` / `.pdf` — Distribution of `Same`, `Revised`, and `New` paragraphs by year.
- `charts/Figure_3_Themes_of_Change.png` / `.pdf` — Heatmap of changed paragraph counts across 5 themes.
- `charts/Figure_4_Threshold_Sensitivity.png` / `.pdf` — Sensitivity analysis across similarity threshold pairs (`0.40/0.85`, `0.50/0.90`, `0.60/0.95`).

