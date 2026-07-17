import json

from app.reasoning.llm import llm


CLASSIFICATION_PROMPT = """You are an expert document intelligence engine.

Analyze the document below.

Return ONLY valid JSON.

Format:

{{
    "domain":"",
    "subdomain":"",
    "document_type":"",
    "topics":[],
    "keywords":[]
}}

DOCUMENT:

{sample_text}
"""


def classify_document(
    chunks_path="data/normalized/chunked_document.json",
    output_path="data/normalized/document_metadata.json",
    num_sample_chunks=5,
):
    """Classify a document's domain/topic/keywords from its first few chunks.

    Returns the metadata dict (also saved to output_path).
    """

    with open(chunks_path, "r", encoding="utf-8") as f:
        document = json.load(f)

    sample_text = ""
    for chunk in document["chunks"][:num_sample_chunks]:
        sample_text += chunk["text"]
        sample_text += "\n\n"

    prompt = CLASSIFICATION_PROMPT.format(sample_text=sample_text)

    response = llm.invoke(prompt)
    metadata = json.loads(response.content)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=4, ensure_ascii=False)

    print("DOCUMENT CLASSIFIED")

    return metadata


if __name__ == "__main__":
    classify_document()
