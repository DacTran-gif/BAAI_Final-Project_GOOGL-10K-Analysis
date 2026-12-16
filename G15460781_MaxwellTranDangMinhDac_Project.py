import warnings
import numpy as np
import pandas as pd
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)
years = [2021, 2022, 2023, 2024, 2025]
rows = []

for year in years:
    with open(f"GOOGL_{year}.htm", encoding="utf-8") as f:
        html_text = f.read()
    soup = BeautifulSoup(html_text, "html.parser")
    for line in soup.get_text("\n").split("\n"):
        paragraph = " ".join(line.split())
        if len(paragraph.split()) >= 30:
            rows.append({"Year": year, "Paragraph": paragraph})

df = pd.DataFrame(rows)

vectorizer = TfidfVectorizer(
    stop_words="english",
    token_pattern=r"(?u)\b[a-zA-Z]{2,}\b",
    min_df=3,
    max_df=0.5,
)
X = vectorizer.fit_transform(df["Paragraph"])
words = vectorizer.get_feature_names_out()

n_topics = 8
topic_model = KMeans(n_clusters=n_topics, random_state=0, n_init=10).fit(X)
df["Topic"] = topic_model.labels_
topic_share = pd.crosstab(df["Year"], df["Topic"], normalize="index") * 100

sim_vectorizer = TfidfVectorizer(
    stop_words="english",
    token_pattern=r"(?u)\b[a-zA-Z]{2,}\b",
)
S = sim_vectorizer.fit_transform(df["Paragraph"])

df["Best_Similarity"] = np.nan
for prev, year in zip(years, years[1:]):
    this_rows = df.index[df["Year"] == year]
    prev_rows = df.index[df["Year"] == prev]
    if len(this_rows) > 0 and len(prev_rows) > 0:
        best = cosine_similarity(S[this_rows], S[prev_rows]).max(axis=1)
        df.loc[this_rows, "Best_Similarity"] = best

df["Status"] = np.where(
    df["Best_Similarity"] >= 0.9,
    "Same",
    np.where(df["Best_Similarity"] >= 0.5, "Revised", "New"),
)
df.loc[df["Year"] == years[0], "Status"] = "First year"
status_counts = pd.crosstab(df["Year"], df["Status"])

changed = df[df["Status"].isin(["Revised", "New"])].copy()
vectorizer2 = TfidfVectorizer(
    stop_words="english",
    token_pattern=r"(?u)\b[a-zA-Z]{2,}\b",
    min_df=2,
    max_df=0.5,
)
X_changed = vectorizer2.fit_transform(changed["Paragraph"])
words2 = vectorizer2.get_feature_names_out()

n_themes = 5
theme_model = KMeans(n_clusters=n_themes, random_state=0, n_init=10).fit(X_changed)
changed["Theme"] = theme_model.labels_
themes_by_year = pd.crosstab(changed["Theme"], changed["Year"])
distances = theme_model.transform(X_changed)

print("=== SECTION 2.1: PARAGRAPHS PER YEAR (>= 30 WORDS) ===")
print(df.groupby("Year").size())
print(f"Total paragraphs: {len(df)} | Vocabulary size (X): {X.shape[1]}")

print("\n=== SECTION 2.3: CLUSTER COMPARISON (k = 6, 8, 10) ===")
for k_test in [6, 8, 10]:
    km_test = KMeans(n_clusters=k_test, random_state=0, n_init=10).fit(X)
    print(f"\n--- k = {k_test} ---")
    for c in range(k_test):
        top_w = [words[i] for i in km_test.cluster_centers_[c].argsort()[-8:][::-1]]
        print(f"Cluster {c}: {top_w}")

print("\n=== SECTION 3.1: TOPIC SHARES BY YEAR (%) FOR k = 8 ===")
print(topic_share.round(1))

print("\n=== SECTION 3.2: CHANGE RATE BY YEAR ===")
print(status_counts)
for y in years[1:]:
    sub = df[df["Year"] == y]
    n_chg = sub["Status"].isin(["Revised", "New"]).sum()
    print(f"FY{y}: Total={len(sub)}, Changed={n_chg}, Change Rate={n_chg / len(sub) * 100:.1f}%")

print("\n=== SECTION 3.3: THEMES OF CHANGE BY YEAR (k = 5) ===")
for t in range(n_themes):
    top_t = [words2[i] for i in theme_model.cluster_centers_[t].argsort()[-8:][::-1]]
    print(f"Theme {t}: {top_t}")
print("\nTheme counts by year:")
print(themes_by_year)

print("\n=== SECTION 3.4: REPRESENTATIVE PARAGRAPHS (CLOSEST TO CENTER) ===")
for t in range(n_themes):
    members = np.where(theme_model.labels_ == t)[0]
    closest = members[distances[members, t].argmin()]
    print(f"\n[Theme {t} | FY{changed['Year'].iloc[closest]}]")
    print(changed["Paragraph"].iloc[closest][:500] + "...")

print("\n=== SECTION 3.5: THRESHOLD SENSITIVITY TEST ===")
for low_th, high_th in [(0.4, 0.85), (0.5, 0.9), (0.6, 0.95)]:
    alt = np.where(
        df["Best_Similarity"] >= high_th,
        "Same",
        np.where(df["Best_Similarity"] >= low_th, "Revised", "New"),
    )
    alt[df["Year"] == years[0]] = "First year"
    print(f"\nThresholds (Revised >= {low_th}, Same >= {high_th}):")
    print(pd.crosstab(df["Year"], alt))

# Save all changed paragraphs with their Theme and Status for Chapter 4 reading & quotes
changed.to_csv("GOOGL_changed_themes.csv", index=False)
print("\nSaved full changed paragraphs to GOOGL_changed_themes.csv")