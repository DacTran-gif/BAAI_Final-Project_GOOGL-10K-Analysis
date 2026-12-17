# Alphabet (GOOGL) Form 10-K Textual Analysis (FY2021–FY2025)

An NLP analysis pipeline tracking topic evolution and year-over-year disclosure changes across Alphabet Inc.'s Form 10-K annual reports from FY2021 to FY2025.

## Project Structure

```text
.
├── README.md
├── requirements.txt
├── src/
│   ├── Maxwell Tran_Data.py                       # Download FY2021–FY2025 10-K filings from SEC EDGAR
│   ├── G15460781_MaxwellTranDangMinhDac_Project.py # Parse filings, run TF-IDF/K-Means, similarity & sensitivity checks
│   └── GOOGL_changed_themes.py                    # Generate publication-ready charts and word clouds
├── data/
│   ├── raw/
│   │   └── GOOGL_2021.htm ... GOOGL_2025.htm      # Raw SEC EDGAR Form 10-K HTML/iXBRL filings
│   └── processed/
│       ├── GOOGL_changed_themes.csv               # Revised & New paragraphs with topic, similarity, and theme
│       ├── GOOGL_similarity_all.csv               # Best year-over-year similarity scores for all paragraphs
│       ├── GOOGL_theme_centers.csv                # TF-IDF cluster center weights for the 5 themes
│       └── GOOGL.xlsx                             # Supplementary spreadsheet workbook
└── charts/                                        # Generated figures (.png and .pdf)
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

Run the scripts in order from the repository root:

1. **(Optional) Re-download SEC 10-K filings** (already included in `data/raw/`):
   ```bash
   python "src/Maxwell Tran_Data.py"
   ```
2. **Run topic modeling, similarity tracking, threshold sensitivity tests, and theme clustering**:
   ```bash
   python src/G15460781_MaxwellTranDangMinhDac_Project.py
   ```
3. **Generate figures**:
   ```bash
   python src/GOOGL_changed_themes.py
   ```

## Generated Charts (`charts/`)

- `Figure_1_Topic_Shares.png` / `.pdf` — Topic share heatmap across FY2021–FY2025.
- `Figure_2_Paragraph_Change_Status.png` / `.pdf` — Distribution of `Same`, `Revised`, and `New` paragraphs by year.
- `Figure_3_Themes_of_Change.png` / `.pdf` — Heatmap of changed paragraph counts across 5 themes.
- `Figure_3_Similarity_Histogram.png` / `.pdf` — Distribution of best year-over-year similarity scores with `0.50` and `0.90` cutoffs.
- `Figure_4_Threshold_Sensitivity.png` / `.pdf` — Sensitivity analysis across similarity threshold pairs (`0.40/0.85`, `0.50/0.90`, `0.60/0.95`).
- `Figure_4_Theme_Lines.png` / `.pdf` — Changed paragraph trends by theme across FY2022–FY2025.
- `Figure_5_Theme_Wordclouds.png` / `.pdf` — Side-by-side word clouds for Theme 4 (AI) and Theme 0 (Legal).
- `Figure_5_Wordcloud_Theme0_Legal.png` / `.pdf` & `Figure_5_Wordcloud_Theme4_AI.png` / `.pdf` — Standalone theme word clouds.
