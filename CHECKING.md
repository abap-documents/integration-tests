# Check documents locally

Download the [ten sample projects](https://github.com/abap-documents/templates/releases/download/v0.5.0/ABAP-Documents-Prozesse-2027.1.zip). Extract the file into an empty folder. In the [Studio](https://abap-documents.github.io/app-document-studio/projects.html), open the project file from one of the ten folders. Use fictitious data only.

## Which check fits?

| Question | What to do | What it does not tell |
| --- | --- | --- |
| Was an exported file changed? | Select the extracted copies in the Studio right after they were generated. | The comparison holds for the current generation. Another time stamp in the Word archive can already be a difference. |
| Do the line items agree? | Compare the invoice files with compare.py. | The comparison knows the table layout of the summaries that come with the samples. |
| Is the same version approved? | Open the revision in the private team service and compare it with the manifest. | A local draft has no approval. The manifest carries no signature. |
| Can pricing errors be prevented? | Before approval, compare tax rates, payment terms, discounts and amounts with the source. | A shared wrong source can produce the same wrong values in every format. |

## Comparing the content

Install Python 3 and Poppler with the program pdftotext. In the terminal, change to the folder with compare.py. In the following example the extracted folder INVOICE lies next to it.

```sh
python3 compare.py INVOICE/EX-INVOICE
```

The last parameter is the common file name without its extension. The program reads XML, PDF, DOCX and HTML. It writes a JSON file and an HTML report. Open the report in the browser and save it as PDF through the print dialog. The exit code is not zero when something differs. A read error stops the check. Check trusted local sample files only.

| Message | Meaning and remedy |
| --- | --- |
| buyer or number | The buyer name or the document number is missing in the text read. Check special characters and the assignment of the document. |
| total | The amount of the XML is missing in the summary. Compare currency and rounding. |
| quantity | The quantity of the line named differs. Check partial delivery and unit. |
| missing or changed | Item, order or line value does not agree. Compare line breaks as well. |
| HTML cells | The HTML table has an unexpected number of cells. Check the template used. |

The check is meant for the documents that come with the samples. Any other invoice, the bank details, contract terms, tax admissibility and legally binding approvals are outside its scope.

## Comparing other templates

With Python 3.9 or newer, docdiff.py compares at least two files locally. Use a new output folder. The first file is the reference.

```sh
python3 docdiff.py original.docx copy.pdf export.html --out text-comparison
python3 docdiff.py invoice.txt data.xml --profile fields.json --out field-comparison
python3 docdiff.py scan.png scan.pdf --ocr eng --out scan-comparison
```

The text comparison normalizes Unicode and white space. It takes the order into account. The field comparison uses one regular expression with one group per field. A key such as `.xml` replaces the default pattern for a file extension. Use reviewed local profiles only. Adapt fields.json to your templates. Every field is mandatory. Repeated line items are compared in their order. The example expects unambiguous amounts with a comma or a point and two decimals. Avoid thousands separators.

The output contains report.json and report.html. Exit code 0 means the checked contents agree, 1 means a difference or a missing mandatory field, and 2 means the check failed or the output folder exists already. Print the HTML report as PDF if needed. Reports contain text of the input files.

| Format | Evaluation |
| --- | --- |
| PDF | Poppler with pdftotext. With OCR also pdfinfo and pdftoppm. |
| DOCX, ODT | Paragraphs and headings, text boxes, for Word also headers and footers. Footnotes are read from ODT only. |
| XLSX | Stored cell values without recalculation and display format |
| HTML, XML, SVG | Text, or XML element names and text values |
| TXT, CSV, MD, JSON, ZPL | UTF-8 text |
| PNG, JPEG, TIFF, scanned PDF | Tesseract with an installed language pack. OCR for PDF is limited to 50 pages. |

OCR can confuse characters. Check numbers against the original. The check does not cover signatures, embedded images, formatting or arbitrary business rules. Files up to 30 MB and archives up to 80 MB extracted size are accepted. Process trusted local files only.
