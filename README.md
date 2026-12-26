# integration-tests
Cross-library compatibility, performance and end-to-end tests for abap-documents.

## Reproduce

Use Python 3.10+, Node 22, Git, npm and Poppler (pdftotext). Run `python3 check.py` in a clean checkout. The command creates disposable directories, fetches the exact releases in [the manifest](releases.json), verifies tag targets, and resolves pinned framework sources from the app manifests.

1. Reject duplicate object names and inconsistent framework pins. Lint the combined 7.50 sources including the apps and samples. Individual repos check their Cloud and 702 variants.
2. Check Word examples and templates. Test the business renderer with this release set in place of its original dependency commits in a temporary checkout.
3. Render synthetic orders of 1, 10 and 30 positions. Read back XML, verify Word ZIP integrity and document text, parse SVG, extract PDF text and check HTML and ZPL. Two items at EUR 123.45 plus 19% VAT must total EUR 293.81.
4. Download the synthetic-order artifact from Actions. Inspect the PDF and SVG visually. Timings and byte counts in results/benchmark.json are observations from transpiled code. Startup cost affects the first measurement.

[releases.json](releases.json) is the one list of released revisions. The table in [PLATFORM.md](PLATFORM.md) is written from it by `python3 matrix.py` (the workflow fails while it differs), the start page reads it when it is opened, and the documentation generates its release table from it. An entry with `downport` has ABAP source and a `-702` tag; one without has neither.

To release, add the version to the CHANGELOG.md of the repository and merge. `python3 publish.py` lists every repository whose changelog is ahead of the manifest; `python3 publish.py --publish` creates the releases on `main` and the `-702` tags on the matching downport commit. It needs `gh` with write access to the repositories.

Scheduled and manually triggered runs generate a candidate release manifest. Review the diff, copy approved revisions into releases.json and run the complete workflow before merging. A moved tag fails verification. No SAP, mail, archive or printer connection is used.

## Rendering checks

On Ubuntu install the packages listed in the workflow and run `python3 visual.py` after the installation check. It renders a synthetic confirmation with LibreOffice, checks both generated previews for visible content and compares downsampled reference reports against PNG fixtures. The mean RGB difference threshold of 32/255 catches large changes. Review small typography and layout changes manually. The SSCC fixtures are decoded at three resolutions with ZBar. This only tests digital previews.

The scheduled workflow also proposes a review branch and attempts to open a pull request when revisions change. If organization settings prevent automatic PR creation, the workflow summary links to the comparison. Run Combined installation manually against the candidate branch before review. No automatic merge is enabled.

## Correspondence and editor transfers

Run `python3 messages.py` after `python3 check.py`. It wraps every published message snippet in an ABAP Unit method in a disposable test copy and checks each expected body line. This uses the transpiler and runtime from the combined installation.

The scheduled and manual workflows also load the live site with Chromium. The script checks the installation selector, documentation, invoice total and transfer of a synthetic order number to six editors in the same tab. This step uses the currently deployed apps and requires internet access. It can fail independently of the pinned source installation. No project data is submitted to SAP.

## 0.2.0

Check paired 702 tags, packing slips, print sets, offline scan handling and six editor round trips.

The synthetic-order artifact includes comparison.json. Its baseline comes from [run 51081769046](https://github.com/abap-documents/integration-tests/actions/runs/51081769046). Compare file sizes by format. Runner noise and cold starts affect timing. This comparison applies no timing threshold.

Run python3 scans.py after check.py with Tesseract installed. The scan step records candidates for review, checks the row parser with a known line and rejects malformed and oversized input. It does not certify OCR accuracy. Hosted editor checks also confirm the snapshot label, nonempty content and project ID on return.

## Align consumers

The release manifest is the source of the combined installation. After checkout, run `python3 dependencies.py`. It compares format dependency pins in package-local upstream and 702 files with the corresponding release commits. The workflow saves a summary and one unified patch per affected consumer in the synthetic-order artifact. Inspect each patch, run `git apply --check` against that consumer at the listed revision and apply it on a review branch. Check documentation and run the consumer's tests before publication. External framework revisions have their own compatibility checks. The workflow has no cross-repository write access.

Every installation runs teamcheck.mjs. Pushes to main, scheduled and manual runs also exercise the deployed editors. It routes the private UI to a temporary SQLite database through the local WSGI handler with three simulated users. The author submits a draft, a separate reviewer approves and a reader loads the approved version with editing disabled. No private server or login is contacted.

## 0.3.0

Check public declarations, price calculations up to 10,000 rows, six-format output through 100 rows and 25 additional visual references.

Open results/report.html after the workflow for charts and the pages of the business packs. The workflow runs contracts.py after checkout. Inspect api.diff against the previous release, document any incompatible changes and run python3 contracts.py --record only after review. The normalized declarations are a conservative textual check. Formatting or additions may require review. The check cannot prove semantic compatibility.

performance.mjs discards one warmup, measures seven full renderings at each size up to 100 lines three renderings of 1,000 lines and three calculation runs for 10,000 lines. performance.json reports median, nearest-rank p95, sampled process RSS and file sizes. The separate scenario.mjs benchmark retains the single-run series for historical context. quality.py stops when a median exceeds its budget. The numbers are no claim about SAP performance. format_matrix.py parses actual output, checks order identity in ZPL, reads SVG, checks line counts and compares totals in XML, PDF, DOCX and HTML. visual.py compares the static reports with their references and checks that every business pack names its document. Human review is required for subtle layout changes.

## 2027.2 preview

Run `python3 docdiff.py first.docx second.pdf --out review` for a text comparison. Supply `--profile fields.json` for custom labels and repeating fields. Use trusted profiles and a new output directory. Reports cover extracted content only. Inspect OCR manually. Run `python3 -m unittest test_docdiff test_tools` for container, extraction, differences and error tests; it needs no checkout of the libraries.

## 2027.1 preview

Use [the upgrade guide and readiness matrix](PLATFORM.md). The full renderer now runs through 1,000 positions. At 10,000 rows only calculation runs. The quality job enforces the timing budgets and compares each generated summary against CII. visual.py checks generated PDF pages against a coarse grayscale baseline. Run `python3 compare.py results/lines-30` with Poppler installed for a JSON and printable HTML report. Use trusted synthetic files with a common stem. The normalized checks cover buyer, number, total and ordered line names and amounts. Quantity is compared in Word and PDF. This is specific to the included summaries. It does not interpret arbitrary layouts or validate legal compliance. The workflow also alters each of four formats separately to verify that differences are detected.

[How to check documents locally](CHECKING.md)

The hosted native.mjs test opens all six editors in sequence, requests a rendered file and checks the actual bytes inside the resulting project ZIP. For offline verification use STUDIO with a local root URL ending in a slash, as for process.mjs and platform.mjs. native.mjs and platform.mjs then block requests outside that origin.

## Source SDK

After check.py and contracts.py, run `python3 sdk.py` to collect the pinned ABAP sources, licenses, release matrix, comparison scripts and public signatures. The release includes the ZIP separately. The SDK is for source review. Use the individual tagged repositories with abapGit for installation. Browser bundles, framework dependencies, templates and 7.02 sources are separate downloads.

## Migration checks

- Keep an old JSON project, import it in Studio and compare seller, buyer, currency, dates, lines and totals after regeneration. Attach originals before saving a ZIP.
- Verify that buyer order, sales order and shipment IDs are distinct. A generic predecessor reference alone no longer sets the purchase order. Follow scripts/roundtrip.mjs in Studio for the billing and rounding checks.
- Use archive_flow.py for approved local output, and quality.py for amounts, line edits and inserted rows. These scripts use fixtures produced by the combined workflow.

## 2027.4 preview

Run packages.py after check.py to export per-repository ZIPs for both tagged ABAP source families. The package index includes commit IDs, checksums and abapGit metadata indicators. Install a consistent family. Third-party frameworks, host-specific settings, the separate template bundle and the Studio web runtime are outside the ABAP source archive. SAP activation is unverified.

The visual-baselines folder contains 256 × 384 grayscale samples from the previous combined release (run 51324391638). Each region and overall page must remain within the tolerances in visual.py. Update references deliberately after reviewing changed outputs. The performance check enforces median limits for synthetic cases only. The browser workflow exercises the deployed applications with sample data, including approval, retry, confirmation and outstanding quantities.
