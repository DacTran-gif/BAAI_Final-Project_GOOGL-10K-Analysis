import os
import time
from pathlib import Path

import requests

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

# SEC EDGAR blocks automated requests that do not identify the sender.
# Put your own name and email here, or set the SEC_USER_AGENT environment variable:
#   macOS / Linux:  export SEC_USER_AGENT="Your Name your_email@example.com"
#   Windows (cmd):  set SEC_USER_AGENT=Your Name your_email@example.com
PLACEHOLDER_USER_AGENT = "Your Name your_email@example.com"
USER_AGENT = os.environ.get("SEC_USER_AGENT", PLACEHOLDER_USER_AGENT)

headers = {"User-Agent": USER_AGENT, "Accept-Encoding": "gzip, deflate"}
reports = {
    2021: "https://www.sec.gov/Archives/edgar/data/1652044/000165204422000019/goog-20211231.htm",
    2022: "https://www.sec.gov/Archives/edgar/data/1652044/000165204423000016/goog-20221231.htm",
    2023: "https://www.sec.gov/Archives/edgar/data/1652044/000165204424000022/goog-20231231.htm",
    2024: "https://www.sec.gov/Archives/edgar/data/1652044/000165204425000014/goog-20241231.htm",
    2025: "https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm",
}

FORCE_DOWNLOAD = False      # True = download again even if a valid file exists
MIN_VALID_BYTES = 200_000   # each 10-K is 2 to 3 MB; SEC error pages are a few KB

for year, url in reports.items():
    path = RAW_DIR / f"GOOGL_{year}.htm"
    if path.exists() and path.stat().st_size >= MIN_VALID_BYTES and not FORCE_DOWNLOAD:
        print(f"FY{year}: {path.name} already saved, skipping")
        continue

    if USER_AGENT == PLACEHOLDER_USER_AGENT:
        raise SystemExit(
            f"FY{year}: {path.name} needs to be downloaded. Add your name and email to "
            "PLACEHOLDER_USER_AGENT in this file, or set the SEC_USER_AGENT "
            "environment variable, then run again."
        )

    response = requests.get(url, headers=headers, timeout=60)
    response.raise_for_status()
    html_text = response.text

    # Check the content before writing, so an error page never replaces a real filing.
    if "Undeclared Automated Tool" in html_text or len(html_text) < MIN_VALID_BYTES:
        raise SystemExit(
            f"FY{year}: SEC returned an error page instead of the 10-K. "
            "Check your name and email in the User-Agent, then try again later."
        )

    path.write_text(html_text, encoding="utf-8")
    print(f"FY{year}: saved {path.name} ({len(html_text) / 1e6:.1f} MB)")
    time.sleep(2)  # stay well under SEC's limit of 10 requests per second
