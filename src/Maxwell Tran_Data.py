from pathlib import Path
import time
import requests

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

# SEC EDGAR requires a User-Agent header with a name/contact email
headers = {"User-Agent": "YourName your_email@example.com"}
reports = {
    2021: "https://www.sec.gov/Archives/edgar/data/1652044/000165204422000019/goog-20211231.htm",
    2022: "https://www.sec.gov/Archives/edgar/data/1652044/000165204423000016/goog-20221231.htm",
    2023: "https://www.sec.gov/Archives/edgar/data/1652044/000165204424000022/goog-20231231.htm",
    2024: "https://www.sec.gov/Archives/edgar/data/1652044/000165204425000014/goog-20241231.htm",
    2025: "https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm",
}

for year, url in reports.items():
    html_text = requests.get(url, headers=headers).text
    with open(RAW_DIR / f"GOOGL_{year}.htm", "w", encoding="utf-8") as f:
        f.write(html_text)
    time.sleep(2)