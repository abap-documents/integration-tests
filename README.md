# integration-tests
Cross-library compatibility, performance and end-to-end tests for abap-documents.

## Reproduce

Use Python 3.10+, Node 22, Git, npm and Poppler (pdftotext). Run `python3 check.py` in a clean checkout. The command creates disposable directories, fetches the exact releases in [the manifest](releases.json), verifies tag targets, and resolves pinned framework sources from the app manifests.

1. Reject duplicate object names and inconsistent framework pins. Lint the combined 7.50 sources including the apps and samples. Individual repos check their Cloud and 702 variants.
2. Check Word examples and templates. Test the business renderer with this release set in place of its original dependency commits in a temporary checkout.
3. Render synthetic orders of 1, 10 and 30 positions. Read back XML, verify Word ZIP integrity and document text, parse SVG, extract PDF text and check HTML and ZPL. Two items at EUR 123.45 plus 19% VAT must total EUR 293.81.
4. Download the synthetic-order artifact from Actions. Inspect the PDF and SVG visually. Timings and byte counts in results/benchmark.json are observations from transpiled code. Startup cost affects the first measurement.

Scheduled and manually triggered runs generate a candidate release manifest. Review the diff, copy approved revisions into releases.json and run the complete workflow before merging. A moved tag fails verification. No SAP, mail, archive or printer connection is used.

## Rendering checks

On Ubuntu install the packages listed in the workflow and run `python3 visual.py` after the installation check. It renders a synthetic confirmation with LibreOffice, checks both generated previews for visible content and compares downsampled reference reports against PNG fixtures. The mean RGB difference threshold of 32/255 catches large changes. Review small typography and layout changes manually. The SSCC fixtures are decoded at three resolutions with ZBar. This only tests digital previews.

The scheduled workflow also proposes a review branch and attempts to open a pull request when revisions change. If organization settings prevent automatic PR creation, the workflow summary links to the comparison. Run Combined installation manually against the candidate branch before review. No automatic merge is enabled.

## Correspondence and editor transfers

Run `python3 messages.py` after `python3 check.py`. It wraps every published message snippet in an ABAP Unit method in a disposable test copy and checks each expected body line. This uses the transpiler and runtime from the combined installation.

The scheduled and manual workflows also load the live site with Chromium. The script checks the installation selector, documentation, invoice total and transfer of a synthetic order number to six editors in the same tab. This step uses the currently deployed apps and requires internet access. It can fail independently of the pinned source installation. No project data is submitted to SAP.
