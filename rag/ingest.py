from pypdf import PdfReader
from pathlib import Path

PDF_PATH = Path(__file__).resolve().parent.parent \
    /"data"/"HomeLab-Raspberry-Pi-Documentation.pdf"

def main():
    reader = PdfReader(PDF_PATH)
    print(f"Total length: {len(reader.pages)}")

if __name__ == "__main__":
    main()