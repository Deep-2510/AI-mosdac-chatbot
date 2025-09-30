import requests, time, os, json, warnings
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning
from urllib.parse import urljoin, urlparse
from tqdm import tqdm

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

START_URLS = ["https://www.mosdac.gov.in"]
MAX_PAGES = 200
OUTPUT = "data/docs.jsonl"
DELAY = 0.5


def extract_text_from_html(html, url):
    soup = BeautifulSoup(html, "html.parser")
    for s in soup(["script", "style", "noscript"]):
        s.decompose()
    title = soup.title.string.strip() if soup.title else ""
    headers = " ".join([h.get_text(" ", strip=True) for h in soup.find_all(["h1","h2","h3"])])
    paragraphs = " ".join([p.get_text(" ", strip=True) for p in soup.find_all("p")])
    md = soup.find("meta", {"name":"description"})
    meta_desc = md.get("content").strip() if md and md.get("content") else ""
    aria_texts = " ".join([el.get("aria-label","") for el in soup.find_all(attrs={"aria-label": True})])
    return " ".join(filter(None, [title, headers, meta_desc, aria_texts, paragraphs]))

def crawl(start_urls=START_URLS, max_pages=MAX_PAGES, out_path=OUTPUT):
    visited, queue = set(), list(start_urls)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf8") as fout:
        pbar = tqdm(total=max_pages)
        while queue and len(visited) < max_pages:
            url = queue.pop(0)
            if url in visited: continue
            parsed = urlparse(url)
            if parsed.scheme not in ("http","https"): continue
            try:
                time.sleep(DELAY)
                resp = requests.get(url, timeout=10, headers={"User-Agent":"mosdac-helpbot/1.0"})
                if resp.status_code != 200: continue
                text = extract_text_from_html(resp.text, url)
                if len(text) < 50:
                    visited.add(url); continue
                doc = {"url": url, "text": text, "title": parsed.path or url, "fetched_at": time.time()}
                fout.write(json.dumps(doc, ensure_ascii=False)+"\n")
                visited.add(url); pbar.update(1)
                soup = BeautifulSoup(resp.text, "html.parser")
                for a in soup.find_all("a", href=True):
                    joined = urljoin(url, a["href"])
                    if urlparse(joined).netloc.endswith(parsed.netloc):
                        if joined not in visited and joined not in queue:
                            queue.append(joined)
            except Exception:
                visited.add(url); continue
        pbar.close()
    print(f"Saved crawl to {out_path}")

if __name__ == "__main__":
    crawl()
