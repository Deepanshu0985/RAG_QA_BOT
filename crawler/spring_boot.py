import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import os
import time

BASE_URL = "https://docs.spring.io/spring-boot/docs/current/reference/html/"
OUTPUT_DIR = "data/raw"

visited = set()

def is_valid_url(url):
    parsed = urlparse(url)
    return (
        url.startswith(BASE_URL)
        and not url.endswith((".png", ".jpg", ".css", ".js", ".pdf"))
        and parsed.fragment == ""
    )

def clean_text(soup: BeautifulSoup) -> str:
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    return soup.get_text(separator=" ", strip=True)

def crawl(url):
    if url in visited:
        return
    visited.add(url)

    print(f"Crawling: {url}")

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except Exception as e:
        print(f"Failed: {url} → {e}")
        return

    soup = BeautifulSoup(response.text, "html.parser")
    text = clean_text(soup)

    if len(text) > 500:  
        filename = urlparse(url).path.replace("/", "_") or "index"
        with open(f"{OUTPUT_DIR}/{filename}.txt", "w", encoding="utf-8") as f:
            f.write(f"URL: {url}\n\n{text}")

    for link in soup.find_all("a", href=True):
        next_url = urljoin(BASE_URL, link["href"])
        if is_valid_url(next_url):
            time.sleep(0.3)  
            crawl(next_url)

if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    crawl(BASE_URL)
