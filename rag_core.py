import chromadb
from pypdf import PdfReader
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

embedder = SentenceTransformer("all-MiniLM-L6-v2")
db = chromadb.PersistentClient(path="db")
collection = db.get_or_create_collection("accessiq")


def read_file(file):
    if file.name.lower().endswith(".pdf"):
        text = ""
        for page in PdfReader(file).pages:
            text += (page.extract_text() or "") + "\n"
        return text
    return file.read().decode("utf-8", errors="ignore")


def chunk_text(text, size=800, overlap=100):
    chunks = []
    start = 0
    while start < len(text):
        chunks.append(text[start:start + size])
        start += size - overlap
    return chunks


def add_document(text, name, info):
    chunks = chunk_text(text.strip())
    if not chunks:
        return False
    ids, details = [], []
    for i in range(len(chunks)):
        ids.append(f"{info['owner']}-{name}-{i}")
        details.append({"source": name, "level": info["level"], "owner": info["owner"]})
    # remove the old copy of this file first
    collection.delete(where={"$and": [{"source": name}, {"owner": info["owner"]}]})
    collection.add(ids=ids, documents=chunks, metadatas=details,
                   embeddings=embedder.encode(chunks).tolist())
    return True


def hybrid_search(question, where, top=4):
    """Meaning search + keyword search, only inside allowed documents."""
    allowed = collection.get(where=where)  # role filter FIRST
    if not allowed["ids"]:
        return []

    meaning = collection.query(
        query_embeddings=embedder.encode([question]).tolist(),
        n_results=min(top, len(allowed["ids"])), where=where)

    words = []
    for text in allowed["documents"]:
        words.append(text.lower().split())
    keyword = BM25Okapi(words).get_scores(question.lower().split())
    order = sorted(range(len(keyword)), key=lambda i: keyword[i], reverse=True)[:top]

    # merge both rankings: a higher position gives more points
    points = {}
    for rank, doc_id in enumerate(meaning["ids"][0]):
        points[doc_id] = points.get(doc_id, 0) + 1 / (rank + 1)
    for rank, i in enumerate(order):
        doc_id = allowed["ids"][i]
        points[doc_id] = points.get(doc_id, 0) + 1 / (rank + 1)

    results = []
    for doc_id in sorted(points, key=points.get, reverse=True)[:top]:
        i = allowed["ids"].index(doc_id)
        results.append((allowed["documents"][i], allowed["metadatas"][i]))
    return results
