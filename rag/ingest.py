from pypdf import PdfReader
from pathlib import Path
import re
from rag.chunking import split_large, chunk_by_section
from rag.embeddings import get_model, build_index, save_index 
import numpy as np

PDF_PATH = Path(__file__).resolve().parent.parent \
    /"data"/"HomeLab-Raspberry-Pi-Documentation.pdf"


def print_infos(pages : list[dict]) -> None:
    total_pages = len(pages)
    total_characters = sum(len(p["text"]) for p in pages)

    print("Total pages: ", total_pages)
    print("Number of characters: ", total_characters)
    print(pages[20]["text"])

def load_pages(pdf_path: Path) -> list[dict]:
    reader = PdfReader(pdf_path)
    pages = []

    for i, page in enumerate(reader.pages,  start=1):
        text = page.extract_text().splitlines()      

        if text[0] == "HomeLab Server · Raspberry Pi 3B":
            text.pop(0)

        if re.fullmatch(r"^Page \d+ of \d+$", text[-1]):
            text.pop(-1)

        pages.append ({"page": i, "text":"\n".join(text)})

    return pages

def main():
    pages = load_pages(PDF_PATH)
    #print_infos(pages)

    results = split_large(chunk_by_section(pages))

    model = get_model()
    vectors = build_index(results, model)
    save_index(results, vectors)

    print("Shape:", vectors.shape)
    print("Normas:", np.linalg.norm(vectors, axis=1)[:3])
    print("Primeiro vetor (5 valores):", vectors[0][:5])

if __name__ == "__main__":
    main()