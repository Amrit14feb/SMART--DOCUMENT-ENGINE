import json
import chromadb

from sentence_transformers import SentenceTransformer


_model = None


def _get_model():
    global _model
    if _model is None:
        print("\nLoading embedding model...\n")
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def generate_embeddings(
    input_path="data/normalized/chunked_document.json",
    db_path="data/vectors",
    collection_name="documents",
):
    """Embed every chunk and store it in the Chroma vector database.

    Resets (drops + recreates) the collection first. Chunk IDs restart at
    CHUNK_1 for every document (see chunk_engine.py), so without a reset,
    processing a second document would either collide with or silently
    mix in embeddings left over from a previous run.

    Returns the number of chunks embedded.
    """

    with open(input_path, "r", encoding="utf-8") as f:
        document = json.load(f)

    model = _get_model()

    client = chromadb.PersistentClient(path=db_path)

    try:
        client.delete_collection(collection_name)
    except Exception:
        pass  # collection didn't exist yet -- nothing to clear

    collection = client.create_collection(collection_name)

    for chunk in document["chunks"]:
        embedding = model.encode(chunk["text"]).tolist()

        collection.add(
            ids=[chunk["chunk_id"]],
            embeddings=[embedding],
            documents=[chunk["text"]],
            metadatas=[{"page": chunk["page_number"]}],
        )

    print("\nEMBEDDING COMPLETE\n")
    print(f"Stored chunks: {len(document['chunks'])}")

    return len(document["chunks"])


if __name__ == "__main__":
    generate_embeddings()