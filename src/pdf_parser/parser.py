import re
from dataclasses import dataclass

try:
    from .reader import PdfWord
except ImportError:
    from reader import PdfWord


DATE_PATTERN = r"\b\d{2}/\d{2}/\d{4}\b"
ALBARAN_PATTERN = r"\bALB-\d{4}-\d+\b"
ENTREGA_PATTERN = r"\bENT-\d{4}-\d+\b"


@dataclass
class DeliveryLine:
    reference: str | None = None
    description: str | None = None
    units: str | None = None
    unit_price: str | None = None
    total_amount: str | None = None


@dataclass
class DeliveryNote:
    file_name: str
    delivery_note_number: str | None = None
    delivery_date: str | None = None
    delivery_reference: str | None = None
    lines: list[DeliveryLine] | None = None


def parse_delivery_note(words: list[PdfWord], file_name: str) -> DeliveryNote:
    return DeliveryNote(
        file_name=file_name,
        delivery_note_number=find_first_match(words, ALBARAN_PATTERN),
        delivery_date=find_first_match(words, DATE_PATTERN),
        delivery_reference=find_first_match(words, ENTREGA_PATTERN),
        lines=parse_table_lines(words),
    )


def find_first_match(words: list[PdfWord], pattern: str) -> str | None:
    for word in words:
        if re.match(pattern, word.text):
            return word.text

    return None


def parse_table_lines(words: list[PdfWord]) -> list[DeliveryLine]:
    rows = group_words_by_row(words)

    lines: list[DeliveryLine] = []
    inside_table = False

    for row_words in rows:
        row_text = " ".join(word.text for word in row_words)

        if "Mercancías entregadas" in row_text:
            inside_table = True
            continue

        if inside_table and "Totales" in row_text:
            inside_table = False
            continue

        if not inside_table:
            continue

        if is_table_header(row_text):
            continue

        line = parse_delivery_line(row_words)

        if is_valid_line(line):
            lines.append(line)

    return lines


def parse_delivery_line(row_words: list[PdfWord]) -> DeliveryLine:
    line = DeliveryLine()

    for word in row_words:
        column = detect_column(word)

        if column == "reference":
            line.reference = append_text(line.reference, word.text)
        elif column == "description":
            line.description = append_text(line.description, word.text)
        elif column == "units":
            line.units = append_text(line.units, word.text)
        elif column == "unit_price":
            line.unit_price = append_text(line.unit_price, word.text)
        elif column == "total_amount":
            line.total_amount = append_text(line.total_amount, word.text)

    return line


def group_words_by_row(words: list[PdfWord], tolerance: float = 5.0) -> list[list[PdfWord]]:
    sorted_words = sorted(words, key=lambda word: (word.page, word.top, word.x0))

    rows: list[list[PdfWord]] = []

    for word in sorted_words:
        if not rows:
            rows.append([word])
            continue

        current_row = rows[-1]
        current_page = current_row[0].page
        current_y = current_row[0].top

        if word.page == current_page and abs(word.top - current_y) <= tolerance:
            current_row.append(word)
        else:
            rows.append([word])

    for row in rows:
        row.sort(key=lambda word: word.x0)

    return rows


def detect_column(word: PdfWord) -> str | None:
    x = word.x0

    if 60 <= x < 130:
        return "reference"

    if 130 <= x < 280:
        return "description"

    if 280 <= x < 350:
        return "units"

    if 350 <= x < 425:
        return "unit_price"

    if 425 <= x < 520:
        return "total_amount"

    return None


def is_table_header(row_text: str) -> bool:
    header_words = [
        "Referenci",
        "Descripción",
        "Número",
        "unidades",
        "Precio",
        "unitario",
        "Importe",
        "total",
    ]

    return any(word in row_text for word in header_words)


def is_valid_line(line: DeliveryLine) -> bool:
    return bool(
        line.reference
        and line.description
        and line.units
        and line.unit_price
        and line.total_amount
    )


def append_text(current: str | None, text: str) -> str:
    if current is None:
        return text

    return f"{current} {text}"
