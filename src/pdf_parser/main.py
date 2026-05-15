from pathlib import Path
import typer

try:
    from .reader import read_pdf_words
    from .parser import parse_delivery_note
    from .export import export_delivery_notes
except ImportError:
    from reader import read_pdf_words
    from parser import parse_delivery_note
    from export import export_delivery_notes

app = typer.Typer()

@app.command()
def debug(pdf:str):
    words = read_pdf_words(pdf)

    for word in words[:50]:
        print(word)

@app.command()
def parse(pdf: str):
    pdf_path = Path(pdf)
    words = read_pdf_words(pdf_path)
    data = parse_delivery_note(words, pdf_path.name)

    print(data)

@app.command()
def export(pdf: str, output: str = "albaranes.csv"):
    pdf_path = Path(pdf)
    words = read_pdf_words(pdf_path)
    note = parse_delivery_note(words, pdf_path.name)

    export_delivery_notes([note], output)

    print(f"CSV generado correctamente: {output}")

@app.command()
def export_folder(
    input_dir: str,
    output: str = "albaranes.csv",
):
    input_path = Path(input_dir)

    if not input_path.exists():
        raise FileNotFoundError(f"No existe el directorio: {input_dir}")

    pdf_files = list(input_path.glob("*.pdf"))

    if not pdf_files:
        print("No se encontraron PDFs.")
        return

    notes = []

    for pdf_file in pdf_files:
        try:
            print(f"Procesando: {pdf_file.name}")

            words = read_pdf_words(pdf_file)

            note = parse_delivery_note(
                words,
                pdf_file.name,
            )

            notes.append(note)

        except Exception as error:
            print(f"Error procesando {pdf_file.name}: {error}")

    export_delivery_notes(notes, output)

    print(f"\nCSV generado correctamente: {output}")

if __name__ == "__main__":
    app()
