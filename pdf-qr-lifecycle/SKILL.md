---
name: pdf-qr-lifecycle
description: Explains how DocVault stores PDFs, generates and reads QR codes, and deletes files. Use when changing upload, QR, delete, or PDF path logic.
---
# PDF and QR Lifecycle

## Upload
1. `upload-pdf` (`DocVualtController`) accepts `.pdf` files only.
2. The controller creates a new GUID (`QRText`) and maps the form to an `UploadPDF` object.
3. `UploadDocVaultPDF` saves the file to `DocVaultPDF/yyyy/MMM/dd/<QRText>/<PDFName>.pdf`
4. A `qr-code.png` that encodes the GUID is saved beside it.
5. `SaveUploadPDF` inserts the `docVaultPDFs` row (`PDFVersion = 1`, `IsDeleted = 0`).

## Resolving a QR Code
- `getPdf/{qrText}` looks up `PDFPath` by `QRText` and prepends `DocVaultApiUrl`.
- `read-qr-data` decodes an uploaded QR image with ZXing, then performs the same lookup.

## Delete
- Soft delete in the database: `IsDeleted = 1`.
- The PDF and QR image files are removed from disk.

## Rules
- The QR content is the GUID only. Never encode a URL.
- `PDFName` is stored with its extension.
- The folder path comes from `UploadedDate` and `QRText`, and existing rows store the resulting path. Do not change the layout.
- `PDFVersion` is always 1 today. Versioning is not built.

## Before Changing This Code
- Read `UploadDocVaultPDF`, `SaveUploadPDF`, and the domain `DocVault` class first.
- Check whether the change affects already stored `PDFPath` values.
