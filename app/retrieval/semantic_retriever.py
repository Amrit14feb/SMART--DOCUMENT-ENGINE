import chromadb
from sentence_transformers import SentenceTransformer


# -------------------------
# LAZY MODEL / DB LOADING
# -------------------------
# Both the embedding model and the ChromaDB collection used to be loaded as
# a side effect of importing this module. That meant just importing
# semantic_retriever (e.g. transitively, through structured_report_generator)
# required network access and a pre-populated vector DB, even for callers
# that never actually retrieve anything. Loading lazily on first use fixes
# that without changing behavior for real callers.
#
# Note the collection itself is NOT cached (only the client connection is).
# app.embeddings.embedder deletes and recreates the "documents" collection
# for every new document it processes, which gives it a new internal id
# each time. A cached Collection object would keep pointing at the old,
# now-deleted id and fail with "Collection [...] does not exist" on the
# second document processed in the same run -- re-fetching it by name each
# call keeps it pointed at whatever collection currently exists.

_model = None
_client = None


def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def _get_client():
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path="data/vectors")
    return _client


def _get_collection():
    return _get_client().get_collection("documents")


# -------------------------
# RETRIEVAL FUNCTION
# -------------------------

def search_chunks(query, n_results=5, verbose=True):

    model = _get_model()
    collection = _get_collection()

    query_embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results
    )

    if verbose:
        print("\nTOP RETRIEVED CHUNKS\n")
        for i, doc in enumerate(results["documents"][0]):
            print("\n")
            print(f"CHUNK {i+1}\n")
            print(doc[:700])
            print("-" * 80)

    return results["documents"][0]


# -------------------------
# RETRIEVAL WITH SCORES
# -------------------------

def search_chunks_with_scores(query, n_results=5):
    """Retrieve chunks together with a semantic similarity score.

    This is an additive companion to :func:`search_chunks`. The plain
    ``search_chunks`` throws away ChromaDB's distances, which makes real hybrid
    ranking impossible. Here we expose each chunk alongside a similarity score
    in roughly [0, 1] (higher == more similar) so the hybrid scorer can fuse
    semantic relevance with entity/keyword signals.

    Returns:
        A list of dicts: ``{"text": <chunk>, "semantic_score": <float>}``,
        ordered as returned by the vector store (best first).
    """

    model = _get_model()
    collection = _get_collection()

    query_embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
    )

    documents = results["documents"][0]

    # ChromaDB returns distances (smaller == closer). Convert to a bounded
    # similarity so callers get a "higher is better" signal regardless of the
    # underlying metric. 1 / (1 + distance) is metric-agnostic and monotonic.
    distances = results.get("distances")
    if distances and distances[0] is not None:
        distances = distances[0]
    else:
        distances = [0.0] * len(documents)

    scored = []
    for doc, distance in zip(documents, distances):
        similarity = 1.0 / (1.0 + float(distance))
        scored.append({"text": doc, "semantic_score": similarity})

    return scored