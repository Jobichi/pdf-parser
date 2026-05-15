from dataclasses import dataclass
from pathlib import Path
import pdfplumber

@dataclass
class PdfWord:
    page: int
    text: str
    x0: float
    x1: float
    top: float
    bottom: float

def read_pdf_words(pdf_path:str | Path) -> list[PdfWord]:
    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError("No existe el PDF:", pdf_path)
    
    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("El archivo no es un PDF:", pdf_path)
    
    words: list[PdfWord] = []

    with pdfplumber.open(pdf_path) as document:
        for page_number, page in enumerate(document.pages, start=1):
            page_words = page.extract_words()

            for word in page_words:
                words.append(
                    PdfWord(
                        page=page_number,
                        text=word["text"],
                        x0=float(word["x0"]),
                        x1=float(word["x1"]),
                        top=float(word["top"]),
                        bottom=float(word["bottom"]),
                    )
                )

    return words

def read_pdf_text(pdf_path: str | Path) -> str:
    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError("No existe el PDF:", pdf_path)
    
    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("El archivo no es un PDF:", pdf_path)
    
    pages_text: list[str] = []

    with pdfplumber.open(pdf_path) as document:
        for page in document.pages:
            text = page.extract_text() or ""
            pages_text.append(text)

    return "\n".join(pages_text)