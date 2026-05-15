# pdf-parser

Herramienta CLI para extraer datos de albaranes en PDF y exportarlos a CSV.

Actualmente el parser está orientado a documentos con una estructura similar a los ejemplos de `input/`, detectando:

- número de albarán (patrón `ALB-YYYY-N`)
- fecha (`dd/mm/yyyy`)
- referencia de entrega (patrón `ENT-YYYY-N`)
- líneas de tabla entre los bloques "Mercancías entregadas" y "Totales"

## Requisitos

- Python 3.10+
- Dependencias de Python:
  - `pdfplumber`
  - `typer`

## Estructura del proyecto

- `src/pdf_parser/main.py`: comandos CLI.
- `src/pdf_parser/reader.py`: lectura de texto y palabras con coordenadas desde PDF.
- `src/pdf_parser/parser.py`: parseo de cabecera y líneas de detalle.
- `src/pdf_parser/export.py`: exportación de resultados a CSV.
- `input/`: PDFs de ejemplo.
- `output/`: CSV de ejemplo generado.

## Instalación rápida

```bash
python -m venv .venv
source .venv/bin/activate
pip install pdfplumber typer
```

## Uso

Desde la raíz del proyecto:

```bash
python src/pdf_parser/main.py --help
```

### 1) Inspeccionar palabras extraídas

```bash
python src/pdf_parser/main.py debug input/albaran_de_entrega.pdf
```

Muestra por consola las primeras palabras detectadas con su metadata (útil para depuración).

### 2) Parsear un único PDF

```bash
python src/pdf_parser/main.py parse input/albaran_de_entrega.pdf
```

Imprime un objeto `DeliveryNote` con datos de cabecera y líneas detectadas.

### 3) Exportar un único PDF a CSV

```bash
python src/pdf_parser/main.py export input/albaran_de_entrega.pdf --output output/albaranes.csv
```

### 4) Exportar todos los PDFs de una carpeta

```bash
python src/pdf_parser/main.py export-folder input --output output/albaranes.csv
```

Nota: `export_folder` en código Python se expone en CLI como `export-folder`.

## Formato de salida CSV

El CSV se genera en codificación `utf-8-sig` con estas columnas:

- `archivo`
- `albaran`
- `fecha`
- `entrega`
- `referencia`
- `descripcion`
- `unidades`
- `precio_unitario`
- `importe_total`

Cada fila corresponde a una línea de detalle del albarán.

## Cómo funciona el parseo (resumen)

1. Se extraen palabras del PDF con coordenadas (`x0`, `top`, página).
2. Se agrupan por filas con tolerancia vertical.
3. Se detecta el tramo de tabla entre "Mercancías entregadas" y "Totales".
4. Se asigna cada palabra a columna por rangos de coordenada X.
5. Solo se exportan líneas con todos los campos requeridos.

## Limitaciones actuales

- Dependencia fuerte del layout del PDF (rangos de columnas fijos por coordenadas).
- Si cambia el diseño del documento, puede fallar la detección de líneas.
- Solo procesa archivos `.pdf`.

## Datos de ejemplo existentes

- PDFs en `input/`:
  - `albaran_de_entrega.pdf`
  - `albaran_de_entrega_2.pdf`
  - `albaran_more_pages.pdf`
  - `3-Distribuidos_copia.pdf`
- Ejemplo de salida en `output/albaranes.csv`.
