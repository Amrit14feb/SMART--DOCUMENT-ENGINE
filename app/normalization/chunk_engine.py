import json
import re


def create_chunks(text, chunk_size=1200):
    sentences = re.split(r'(?<=[.!?])\s+', text)

    chunks = []
    current_chunk = ""

    for sentence in sentences:
        if len(current_chunk) + len(sentence) < chunk_size:
            current_chunk += " " + sentence
        else:
            chunks.append(current_chunk.strip())
            current_chunk = sentence

    if current_chunk:
        chunks.append(current_chunk.strip())

    return chunks


def build_chunks(
    input_path="data/normalized/normalized_document.json",
    output_path="data/normalized/chunked_document.json",
    chunk_size=1200,
    overlap=200,
):
    """Split each normalized page into ~chunk_size character chunks.

    Returns the chunked document dict (also saved to output_path).
    Note: `overlap` is accepted for interface stability with the rest of
    the pipeline but is not yet applied by create_chunks (sentence-based
    splitting, no sliding window) -- a good next improvement.
    """

    with open(input_path, "r", encoding="utf-8") as f:
        document = json.load(f)

    all_chunks = []
    chunk_id = 1

    for page in document["pages"]:
        text = page["clean_text"]
        page_chunks = create_chunks(text, chunk_size=chunk_size)

        for chunk in page_chunks:
            all_chunks.append({
                "chunk_id": f"CHUNK_{chunk_id}",
                "page_number": page["page_number"],
                "text": chunk,
                "char_count": len(chunk),
            })
            chunk_id += 1

    output = {
        "doc_id": document["doc_id"],
        "title": document["title"],
        "chunks": all_chunks,
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=4, ensure_ascii=False)

    print("\nCHUNKING COMPLETE\n")
    print(f"Chunks created: {len(all_chunks)}")

    return output


if __name__ == "__main__":
    build_chunks()
