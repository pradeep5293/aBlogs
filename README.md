# RIL Integrated Annual Report Summarizer

A small Python utility to download the Reliance Industries Limited (RIL) Integrated Annual Report (IAR) PDF, extract text, parse key metrics, and generate a one-page AI-enhanced summary using full forms (with abbreviations in brackets).

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
```

## Usage

- Download and summarize directly from the official PDF URL:

```bash
python3 generate_report.py --url 'https://www.ril.com/sites/default/files/2025-08/RIL-Integrated-Annual-Report-2024-25.pdf' --out ril_one_pager.txt
```

- Or summarize a local PDF (already downloaded):

```bash
python3 generate_report.py --pdf /path/to/RIL-Integrated-Annual-Report-2024-25.pdf --out ril_one_pager.txt
```

- Print to standard output instead of saving to a file:

```bash
python3 generate_report.py --pdf ril.pdf
```

## Notes

- The parser is resilient to missing fields. If a metric is not clearly present in the text extraction, the tool will mark it as "Not available".
- The output uses full forms with abbreviations in brackets, following the requested style.
- For very large PDFs or slow networks, prefer downloading the file once and using the `--pdf` option.