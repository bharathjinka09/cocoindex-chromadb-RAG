import chromadb
from sentence_transformers import SentenceTransformer

CHROMA_PATH = "./chromadb_data"
COLLECTION_NAME = "rag_doc_chunks"

client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = client.get_collection(name=COLLECTION_NAME)
embedder = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")


def retrieve(query: str, top_k: int = 5, filename_filter: str | None = None) -> list[dict]:
    q_vec = embedder.encode(query, normalize_embeddings=True).tolist()
    where = {"filename": filename_filter} if filename_filter else None

    res = collection.query(
        query_embeddings=[q_vec],
        n_results=top_k,
        where=where,
        include=["documents", "metadatas", "distances"],
    )

    hits = []
    ids = res["ids"][0]
    docs = res["documents"][0]
    metas = res["metadatas"][0]
    dists = res["distances"][0]

    for doc_id, text, meta, dist in zip(ids, docs, metas, dists):
        hits.append({
            "id": doc_id,
            "filename": meta.get("filename"),
            "text": text,
            "score": float(1 - dist),
        })
    return hits


if __name__ == "__main__":
    for hit in retrieve("How does incremental indexing avoid re-embedding?"):
        print(f"{hit['score']:.3f} | {hit['filename']}: {hit['text'][:120]}")
