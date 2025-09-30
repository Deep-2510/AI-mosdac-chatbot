import os, json, pickle
import numpy as np
import faiss
from tqdm import tqdm
from sentence_transformers import SentenceTransformer

CHUNKS_PATH="data/chunks.jsonl"
INDEX_DIR="data/index"
MODEL_NAME="all-mpnet-base-v2"

def build_index(chunks_path=CHUNKS_PATH, index_dir=INDEX_DIR, model_name=MODEL_NAME):
    os.makedirs(index_dir, exist_ok=True)
    model = SentenceTransformer(model_name)
    texts, metas = [], []
    for line in open(chunks_path,"r",encoding="utf8"):
        obj=json.loads(line)
        texts.append(obj["text"])
        metas.append({"chunk_id": obj["chunk_id"], "doc_url": obj["doc_url"], "title": obj["title"]})
    embeddings=[]
    for i in tqdm(range(0,len(texts),64)):
        embeddings.append(model.encode(texts[i:i+64], convert_to_numpy=True))
    embeddings=np.vstack(embeddings).astype("float32")
    faiss.normalize_L2(embeddings)
    index=faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)
    faiss.write_index(index, os.path.join(index_dir,"faiss.index"))
    with open(os.path.join(index_dir,"metas.pkl"),"wb") as f: pickle.dump(metas,f)
    print("Index built:", index.ntotal)

def query_index(query, topk=5, index_dir=INDEX_DIR, model_name=MODEL_NAME):
    model=SentenceTransformer(model_name)
    q_emb=model.encode([query],convert_to_numpy=True).astype("float32")
    faiss.normalize_L2(q_emb)
    index=faiss.read_index(os.path.join(index_dir,"faiss.index"))
    D,I=index.search(q_emb,topk)
    metas=pickle.load(open(os.path.join(index_dir,"metas.pkl"),"rb"))
    return [{"score":float(s),"meta":metas[idx]} for s,idx in zip(D[0],I[0]) if idx<len(metas)]

if __name__=="__main__":
    build_index()
    print(query_index("satellite data"))
