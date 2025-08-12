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

## AI Provider (optional)

To enable Artificial Intelligence (AI) summarization using OpenAI:

1. Create a `.env` file in the project root with your key:

```
OPENAI_API_KEY=sk-your-key-here
```

2. Run with the OpenAI provider (you can choose a different model):

```bash
python3 generate_report.py --url 'https://www.ril.com/sites/default/files/2025-08/RIL-Integrated-Annual-Report-2024-25.pdf' \
  --provider openai --model gpt-4o-mini --full-forms --out ril_one_pager.txt
```

If no provider is specified, the tool uses a deterministic template formatter.

## Local test without network

You can generate a tiny sample Portable Document Format (PDF) with synthetic metrics to validate the pipeline:

```bash
python3 - <<'PY'
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
c = canvas.Canvas('sample_ril.pdf', pagesize=letter)
text = c.beginText(40, 750)
text.textLine('Consolidated Revenue: ₹10,00,122 crore')
text.textLine('Profit After Tax: ₹79,020 crore')
text.textLine('Earnings Per Share: 102.9')
text.textLine('Net worth: ₹7,42,922 crore')
text.textLine('Debt to equity ratio: 0.41')
text.textLine('Market capitalization: ₹20,14,011 crore')
text.textLine('Retail Revenue: ₹3,06,848 crore EBITDA: ₹23,082 crore 18,836 stores 79.1 million square feet')
text.textLine('Digital Services Revenue: ₹1,32,938 crore EBITDA: ₹56,697 crore 481.8 million subscribers 148.5 billion Gigabytes')
text.textLine('Oil to Chemicals Revenue: ₹5,64,749 crore EBITDA: ₹62,393 crore Throughput 78.2 million metric tonnes')
text.textLine('Exploration and Production Revenue: ₹24,439 crore EBITDA: ₹20,191 crore Gas 242 billion cubic feet Oil 4.43 million barrels')
c.drawText(text)
c.showPage()
c.save()
PY

python3 generate_report.py --pdf sample_ril.pdf --full-forms --out sample_one_pager.txt
cat sample_one_pager.txt | sed -n '1,120p'
```