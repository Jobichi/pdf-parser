import csv
from pathlib import Path

try:
    from .parser import DeliveryNote
except ImportError:
    from parser import DeliveryNote

CSV_FIELDS = [
    "archivo",
    "albaran",
    "fecha",
    "entrega",
    "referencia",
    "descripcion",
    "unidades",
    "precio_unitario",
    "importe_total",
]

def export_delivery_notes(notes: list[DeliveryNote], output: str | Path) -> None:
    output = Path(output)

    with open(output, "w", newline="", encoding="utf-8-sig") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)
        writer.writeheader()

        for note in notes:
            for line in note.lines or []:
                writer.writerow(
                    {
                        "archivo": note.file_name,
                        "albaran": note.delivery_note_number,
                        "fecha": note.delivery_date,
                        "entrega": note.delivery_reference,
                        "referencia": line.reference,
                        "descripcion": line.description,
                        "unidades": line.units,
                        "precio_unitario": line.unit_price,
                        "importe_total": line.total_amount,
                    }
                )
