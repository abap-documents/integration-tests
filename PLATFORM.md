# ABAP Documents preview

This release combines the source pins in [releases.json](releases.json). Use [the installer](https://abap-documents.github.io/#install) for the installation order. Keep the chosen source family consistent. Copy your existing version list, export Studio projects and keep old templates before upgrading. In a separate checkout compare outputs using the same inputs. Restore the entire previous set and the original project files if values drift.

## Upgrade from 2027.4

- Seven packages are part of others now. Remove the old package before pulling the new release, because both contain the same class: abap-branding, abap-document-checks and abap-document-flow are in abap-business-documents 0.7, abap-document-archive in abap-output 0.5, abap-templates in abap-textblocks 0.4, app-output-manager in app-document-archive 0.2. The names of these classes stay. The editor of app-html-editor is the email frame of app-textblock-editor 0.6.
- abap-layout 0.3 is JavaScript only and has no -702 tag. Remove the ABAP package; its class is in abap-business-documents 0.7.
- `zabapdoc_cl_adoc_einv=>compare` has no parameter `language` any more: drop it from the call. `validate` checks more rules of EN 16931 and can report an invoice that passed before.
- The PDF of abap-layout wraps lines between words and repeats the header of a table, so page breaks can move.
- The packs of templates 0.8 are English only and are in `en/packs`.

## Upgrade to 2027.4

- Export old projects and keep the original templates and ledger files. Studio migrates older JSON on import. Check totals and export a ZIP. A ledger is a separate file.
- Continue using fixed PDF mode for existing ABAP classes and Adobe imports. Dynamic mode uses its own JSON layout and the abap-layout 0.2 renderer. Copy the fonts directory when embedding it. Verify the glyph coverage and check pagination separately in each format.
- Choose one stream per order in Studio. Keep positive prices and distinct item names. Record subsequent changes in the flow view and review outstanding quantities. Local allocations are separate from financial posting.
- Use the archive and output apps on the same origin. The local demo shares IndexedDB. Approval belongs to one exact revision. Output actions simulate provider replies.
- The comparison app now reports invalid numeric fields separately. Review date, currency and quantity profiles. The English packs can be regenerated with node english.mjs in templates.
- Downgrade all components together using the previous release matrix and original files. The source SDK excludes browser dependencies. Download the Studio offline package for browser use.

## Upgrade to 2027.3

- Business documents 0.6 separates buyer_order, sales_order, shipment and preceding from the immediate reference. Migrate calls that previously relied on reference being the buyer order. Verify the generated XML against the original chain.
- Studio 0.7 freezes unit prices by default for partial deliveries. To preserve earlier tier behavior choose recalculation. Import a legacy JSON file first, then save an updated ZIP. JSON alone omits binary attachments.
- Use the editable native summary alongside the image proof. Check page breaks and Western font coverage before switching renderers.
- Test approval against the precise archived version. Output 0.4 accepts up to 64 MB and 64 entries for preview. Keep old packages during migration.

## Earlier changes

- Business documents 0.5 adds quantity reconciliation, volume pricing and outstanding balances. Preserve posted lines and units when integrating the new helpers.
- The six editors at 0.5 can send the last rendered file back to Studio 0.6.1. Use Preview first. Export the ZIP before navigating away.
- Studio 0.6 provides image-based proofs and a separate originals folder. Save your old JSON projects first. New fields default to zero in older projects. Offline users should export before stopping the local server.
- Use docdiff.py for normalized text or explicit field profiles. [The instructions](CHECKING.md) describe supported formats, OCR and error handling.

## Previous preview

- Business documents 0.4 adds successor references and changes commercial captions, quote validity and Word paragraphs. Review text-based integrations and reference expectations.
- Studio 0.5 maps quotation links to quotations. Select Invoice to create invoice XML. CSV accepts a sixth unit discount column. Existing five-field rows retain their net unit price.
- Templates 0.5 provides HTML print forms. Page groups cover 12 items. Long content can wrap.
- Run the combined workflow for public declarations, synthetic order comparison, review roles, large orders, label scans, page checks and deployed browser interactions.

## Compatibility and readiness

These are source and browser checks. Each entry remains in the 0.x series. Review the dependency patches produced by dependencies.py and system-specific activation before considering a stable API. The profile is not a certification of SAP compatibility, accounting compliance or physical delivery.

| Component | Source | Standard 7.02 | Before 1.0 |
| --- | --- | --- | --- |
| abap-branding | [v0.1.0](https://github.com/abap-documents/abap-branding/tree/v0.1.0) | [v0.1.0-702](https://github.com/abap-documents/abap-branding/tree/v0.1.0-702) | Fonts and logo parity |
| abap-business-documents | [v0.6.0](https://github.com/abap-documents/abap-business-documents/tree/v0.6.0) | [v0.6.0-702](https://github.com/abap-documents/abap-business-documents/tree/v0.6.0-702) | Partial settlement and pricing policy |
| abap-chart | [v0.6.0](https://github.com/abap-documents/abap-chart/tree/v0.6.0) | [v0.6.0-702](https://github.com/abap-documents/abap-chart/tree/v0.6.0-702) | Large chart readability |
| abap-document-archive | [v0.1.0](https://github.com/abap-documents/abap-document-archive/tree/v0.1.0) | [v0.1.0-702](https://github.com/abap-documents/abap-document-archive/tree/v0.1.0-702) | Authorization and retention policy |
| abap-document-checks | [v0.1.0](https://github.com/abap-documents/abap-document-checks/tree/v0.1.0) | [v0.1.0-702](https://github.com/abap-documents/abap-document-checks/tree/v0.1.0-702) | Independent field extraction |
| abap-document-flow | [v0.1.0](https://github.com/abap-documents/abap-document-flow/tree/v0.1.0) | [v0.1.0-702](https://github.com/abap-documents/abap-document-flow/tree/v0.1.0-702) | Durable locks and accounting policy |
| abap-docx | [v0.6.0](https://github.com/abap-documents/abap-docx/tree/v0.6.0) | [v0.6.0-702](https://github.com/abap-documents/abap-docx/tree/v0.6.0-702) | Word compatibility and nested content |
| abap-einvoice | [v0.6.0](https://github.com/abap-documents/abap-einvoice/tree/v0.6.0) | [v0.6.0-702](https://github.com/abap-documents/abap-einvoice/tree/v0.6.0-702) | Jurisdiction and validator updates |
| abap-html | [v0.3.0](https://github.com/abap-documents/abap-html/tree/v0.3.0) | [v0.3.0-702](https://github.com/abap-documents/abap-html/tree/v0.3.0-702) | Mail client rendering |
| abap-label | [v0.6.0](https://github.com/abap-documents/abap-label/tree/v0.6.0) | [v0.6.0-702](https://github.com/abap-documents/abap-label/tree/v0.6.0-702) | Physical barcode and printer profiles |
| abap-layout | [v0.2.0](https://github.com/abap-documents/abap-layout/tree/v0.2.0) | [v0.2.0-702](https://github.com/abap-documents/abap-layout/tree/v0.2.0-702) | Unicode coverage and page breaks |
| abap-output | [v0.4.0](https://github.com/abap-documents/abap-output/tree/v0.4.0) | [v0.4.0-702](https://github.com/abap-documents/abap-output/tree/v0.4.0-702) | Delivery receipts and recovery |
| abap-pdf | [v0.10.0](https://github.com/abap-documents/abap-pdf/tree/v0.10.0) | [v0.10.0-702](https://github.com/abap-documents/abap-pdf/tree/v0.10.0-702) | Pagination and accessibility |
| abap-sap-integration | [v0.2.1](https://github.com/abap-documents/abap-sap-integration/tree/v0.2.1) | [v0.2.1-702](https://github.com/abap-documents/abap-sap-integration/tree/v0.2.1-702) | Mapping, authorization and activation |
| abap-templates | [v0.1.0](https://github.com/abap-documents/abap-templates/tree/v0.1.0) | [v0.1.0-702](https://github.com/abap-documents/abap-templates/tree/v0.1.0-702) | Catalog persistence and inheritance |
| abap-textblocks | [v0.3.0](https://github.com/abap-documents/abap-textblocks/tree/v0.3.0) | [v0.3.0-702](https://github.com/abap-documents/abap-textblocks/tree/v0.3.0-702) | Translation and transport policy |
| app-branding-editor | [v0.1.0](https://github.com/abap-documents/app-branding-editor/tree/v0.1.0) | [v0.1.0-702](https://github.com/abap-documents/app-branding-editor/tree/v0.1.0-702) | Browser round trip and host compatibility |
| app-chart-editor | [v0.5.0](https://github.com/abap-documents/app-chart-editor/tree/v0.5.0) | [v0.5.0-702](https://github.com/abap-documents/app-chart-editor/tree/v0.5.0-702) | Browser round trip and host compatibility |
| app-document-archive | [v0.1.0](https://github.com/abap-documents/app-document-archive/tree/v0.1.0) | [v0.1.0-702](https://github.com/abap-documents/app-document-archive/tree/v0.1.0-702) | Host identity, shared persistence and audit |
| app-document-compare | [v0.2.0](https://github.com/abap-documents/app-document-compare/tree/v0.2.0) | [v0.2.0-702](https://github.com/abap-documents/app-document-compare/tree/v0.2.0-702) | OCR and reader compatibility |
| app-document-studio | [v0.8.0](https://github.com/abap-documents/app-document-studio/tree/v0.8.0) | [v0.8.0-702](https://github.com/abap-documents/app-document-studio/tree/v0.8.0-702) | Host approval of native attachments |
| app-docx-template-editor | [v0.5.0](https://github.com/abap-documents/app-docx-template-editor/tree/v0.5.0) | [v0.5.0-702](https://github.com/abap-documents/app-docx-template-editor/tree/v0.5.0-702) | Browser round trip and host compatibility |
| app-einvoice-viewer | [v0.5.0](https://github.com/abap-documents/app-einvoice-viewer/tree/v0.5.0) | [v0.5.0-702](https://github.com/abap-documents/app-einvoice-viewer/tree/v0.5.0-702) | Browser round trip and host compatibility |
| app-html-editor | [v0.5.0](https://github.com/abap-documents/app-html-editor/tree/v0.5.0) | [v0.5.0-702](https://github.com/abap-documents/app-html-editor/tree/v0.5.0-702) | Browser round trip and host compatibility |
| app-label-editor | [v0.5.0](https://github.com/abap-documents/app-label-editor/tree/v0.5.0) | [v0.5.0-702](https://github.com/abap-documents/app-label-editor/tree/v0.5.0-702) | Browser round trip and host compatibility |
| app-output-manager | [v0.1.0](https://github.com/abap-documents/app-output-manager/tree/v0.1.0) | [v0.1.0-702](https://github.com/abap-documents/app-output-manager/tree/v0.1.0-702) | Real providers, credentials and receipts |
| app-pdf-form-editor | [v0.3.0](https://github.com/abap-documents/app-pdf-form-editor/tree/v0.3.0) | [v0.3.0-702](https://github.com/abap-documents/app-pdf-form-editor/tree/v0.3.0-702) | Browser round trip and host compatibility |
| app-textblock-editor | [v0.5.0](https://github.com/abap-documents/app-textblock-editor/tree/v0.5.0) | [v0.5.0-702](https://github.com/abap-documents/app-textblock-editor/tree/v0.5.0-702) | Browser round trip and host compatibility |
| samples | [v0.2.0](https://github.com/abap-documents/samples/tree/v0.2.0) | [v0.2.0-702](https://github.com/abap-documents/samples/tree/v0.2.0-702) | Activation on supported releases |
| templates | [v0.7.0](https://github.com/abap-documents/templates/tree/v0.7.0) | — | Business review of wording |
