# Alphabet (GOOGL) Form 10-K text analysis, FY2021 to FY2025

This project tracks how the topics in Alphabet Inc.'s Form 10-K annual reports shifted from FY2021 to FY2025, and which paragraphs Alphabet kept, revised or added in each year's filing.

## Project structure

```text
.
├── README.md
├── requirements.txt
├── src/
│   ├── Maxwell Tran_Data.py                         # Downloads the five 10-K filings from SEC EDGAR
│   ├── G15460781_MaxwellTranDangMinhDac_Project.py  # Runs the analysis and writes data/processed/
│   └── GOOGL_changed_themes.py                      # Draws the figures in charts/
├── data/
│   ├── raw/                                         # GOOGL_2021.htm to GOOGL_2025.htm
│   └── processed/                                   # CSV and Excel output of the analysis
└── charts/                                          # Figures as PNG and PDF
```

`src/Maxwell Tran_Data.py` downloads the five filings into `data/raw/`. It skips any filing that is already saved there.

`src/G15460781_MaxwellTranDangMinhDac_Project.py` splits each filing into paragraphs of 30 words or more and groups them into 8 topics with TF-IDF and K-Means. It also prints the clusters for k = 6 and k = 10 for comparison. Each paragraph is then matched with the most similar paragraph in the previous year's filing by cosine similarity and labelled Same (0.90 or higher), Revised (0.50 up to 0.90) or New (below 0.50). The Revised and New paragraphs are grouped into 5 themes. The script then repeats the labelling under other cutoffs as a sensitivity check.

`src/GOOGL_changed_themes.py` draws the figures. It reads every number from `data/processed/`, so the figures match the latest run of the analysis. The figure file names are set in one place, `FIGURE_FILES`, near the top of the script.

### Files in data/processed

| File | Contents |
| --- | --- |
| `GOOGL_changed_themes.csv` | The 703 paragraphs labelled Revised (498) or New (205) from FY2022 to FY2025, with year, topic, similarity score, status and theme |
| `GOOGL.xlsx` | The same 703 paragraphs in Excel format, ordered by theme and then by year |
| `GOOGL_similarity_all.csv` | Year and best similarity score for every extracted paragraph (blank for FY2021, which has no earlier filing) |
| `GOOGL_theme_centers.csv` | TF-IDF weight of each term at the center of each of the 5 themes |
| `GOOGL_topic_shares.csv` | Share of each year's paragraphs in each of the 8 topics |
| `GOOGL_status_counts.csv` | Number of Same, Revised and New paragraphs by year |
| `GOOGL_sensitivity_counts.csv` | Number of Revised and New paragraphs by year under each cutoff pair |

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Name and email for SEC downloads

SEC EDGAR blocks automated downloads that do not identify the sender with a name and an email address. This repository does not include anyone's email, so add your own before you download the filings. You can replace the placeholder in `src/Maxwell Tran_Data.py`.

```python
PLACEHOLDER_USER_AGENT = "Your Name your_email@example.com"
```

You can also leave the file unchanged and set an environment variable.

```bash
# macOS / Linux
export SEC_USER_AGENT="Your Name your_email@example.com"

# Windows (Command Prompt)
set SEC_USER_AGENT=Your Name your_email@example.com
```

The five filings are already in `data/raw/`, so this step only matters if you delete them or set `FORCE_DOWNLOAD = True`. If SEC returns an error page, the script stops and leaves the saved filing unchanged.

## Usage

Run the scripts in this order from the repository root.

1. Download the filings. This step is optional because the filings are already included.
   ```bash
   python "src/Maxwell Tran_Data.py"
   ```
2. Run the topic modelling, the year-on-year matching, the theme clustering and the sensitivity checks.
   ```bash
   python src/G15460781_MaxwellTranDangMinhDac_Project.py
   ```
3. Draw the figures from the files written in step 2.
   ```bash
   python src/GOOGL_changed_themes.py
   ```

## Results

The figures below come from the five filings in this repository and follow the order of results sections 3.1 to 3.5. Topic and theme names are provisional labels based on the top words of each cluster.

### Figure 1. Topic shares by fiscal year

Share of each year's extracted paragraphs that falls in each of the 8 topics (section 3.1).

![Topic shares by fiscal year](charts/Figure_1_Topic_Shares.png)

### Figure 2. Same, revised and new paragraphs

Share of each year's paragraphs by status, measured against the previous year's filing (section 3.2).

![Same, revised and new paragraphs by year](charts/Figure_2_Paragraph_Change_Status.png)

### Figure 3. Themes of changed paragraphs

Number of Revised and New paragraphs in each of the 5 themes, by year (section 3.3).

![Themes of changed paragraphs by year](charts/Figure_3_Themes_of_Change.png)

### Figure 4. Changed paragraphs by theme over time

The counts from Figure 3 drawn as one line per theme. The legend lists the themes from largest to smallest.

![Changed paragraphs by theme over time](charts/Figure_4_Theme_Lines.png)

### Figure 5. Word clouds for the AI theme and the legal theme

Word size shows each term's TF-IDF weight at the center of Theme 4 and Theme 0 (section 3.4). `Figure_5a_Wordcloud_Theme4_AI` and `Figure_5b_Wordcloud_Theme0_Legal` in `charts/` show each panel on its own, sized for slides.

![Word clouds for Theme 4 and Theme 0](charts/Figure_5_Theme_Wordclouds.png)

### Figure 6. Distribution of similarity scores

Best similarity of each paragraph from FY2022 to FY2025 to the previous year's filing, with the 0.50 and 0.90 cutoffs marked (section 3.5).

![Distribution of best similarity scores](charts/Figure_6_Similarity_Histogram.png)

### Figure 7. Change rate under three cutoff pairs

Share of paragraphs labelled Revised or New under each pair of cutoffs, written as Revised cutoff / Same cutoff. The baseline pair is 0.50 / 0.90 (section 3.5).

![Change rate under three cutoff pairs](charts/Figure_7_Threshold_Sensitivity.png)
