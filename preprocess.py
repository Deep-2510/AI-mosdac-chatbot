# preprocess.py
import json
import os
import re
import hashlib
from typing import List
from tqdm import tqdm

def normalize_text(s: str) -> str:
    """Normalize whitespace in text."""
    s = re.sub(r"\s+", " ", s)
    return s.strip()

def chunk_text(text: str, chunk_size=400, overlap=50) -> List[str]:
    """
    Split text into overlapping chunks (approx words, not tokens).
    """
    words = text.split()
    chunks = []
    n = len(words)
    i = 0
    while i < n:
        j = min(i + chunk_size, n)
        chunk = " ".join(words[i:j])
        if chunk.strip():
            chunks.append(normalize_text(chunk))
        if j == n:  # reached the end
            break
        i = max(0, j - overlap)  # move window with overlap
    return chunks

def safe_chunk_id(url: str, idx: int) -> str:
    """
    Generate a stable chunk_id using URL + index.
    """
    url_hash = hashlib.md5(url.encode("utf-8")).hexdigest()[:8]  # short hash
    return f"{url_hash}_{idx}"

def docs_to_chunks(input_path="data/docs.jsonl", out_chunks_path="data/chunks.jsonl"):
    """
    Read crawled documents and split into text chunks for embedding/indexing.
    """
    os.makedirs(os.path.dirname(out_chunks_path), exist_ok=True)
    with open(input_path, "r", encoding="utf8") as fin, open(out_chunks_path, "w", encoding="utf8") as fout:
        for line in tqdm(fin, desc="Chunking docs"):
            doc = json.loads(line)
            text = doc.get("text", "").strip()
            if not text:  # skip empty docs
                continue
            title = doc.get("title", "")
            url = doc.get("url", "")
            chunks = chunk_text(text, chunk_size=400, overlap=80)
            for idx, c in enumerate(chunks):
                item = {
                    "doc_url": url,
                    "title": title,
                    "chunk_id": safe_chunk_id(url, idx),
                    "text": c
                }
                fout.write(json.dumps(item, ensure_ascii=False) + "\n")
    print("✅ Wrote chunks to", out_chunks_path)

if __name__ == "__main__":
    docs_to_chunks()
