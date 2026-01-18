import csv
import os
import time
import requests
from bs4 import BeautifulSoup
from readability import Document
from urllib.parse import urlparse

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; ArticleScraper/1.0)"
}

INPUT_CSV = "pages.csv"
OUTPUT_DIR = "articles"
REQUEST_DELAY = 2  # seconds


def extract_article_text(html: str) -> str:
    """
    Extract main article text using readability + BeautifulSoup
    """
    doc = Document(html)
    content_html = doc.summary(html_partial=True)

    soup = BeautifulSoup(content_html, "html.parser")

    # Remove unwanted elements just in case
    for tag in soup(["script", "style", "noscript", "table"]):
        tag.decompose()

    text = soup.get_text(separator="\n")

    # Clean excessive empty lines
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return "\n".join(lines)


def safe_filename_from_url(url: str) -> str:
    """
    Convert URL to safe filename
    """
    path = urlparse(url).path
    name = path.rsplit("/", 1)[-1] or "index"
    return f"{name}.txt"


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    with open(INPUT_CSV, newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)

        for row in reader:
            url = row["url"]
            print(f"Downloading: {url}")

            response = requests.get(url, headers=HEADERS, timeout=30)
            response.raise_for_status()

            article_text = extract_article_text(response.text)

            filename = safe_filename_from_url(url)
            output_path = os.path.join(OUTPUT_DIR, filename)

            with open(output_path, "w", encoding="utf-8") as f:
                f.write(article_text)

            print(f"Saved to: {output_path}")
            time.sleep(REQUEST_DELAY)


if __name__ == "__main__":
    main()
