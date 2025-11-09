# Test Files für ZurdOCR

## Verwendung mit Postman

1. **Postman Collection importieren**:
   - Öffne Postman
   - Klicke auf "Import"
   - Wähle `ZurdOCR.postman_collection.json` aus dem Hauptverzeichnis

2. **API Key erstellen**:
   - Führe den Request "Admin → Create API Key" aus
   - Der API Key wird automatisch in den Collection Variables gespeichert

3. **Datei hochladen**:
   - Gehe zu "OCR Extraction → Extract Text from PDF"
   - Bei "file" klicke auf "Select Files"
   - Wähle deine PDF-Datei (z.B. `Lebenslauf_Deutsch.pdf`)
   - Klicke "Send"

## Test-Dateien

Platziere deine Test-Dateien in diesem Ordner:

- **PDFs**: Lebenslauf_Deutsch.pdf, Rechnung.pdf, etc.
- **Images**: Screenshot.png, Dokument.jpg, etc.
- **DOCX**: Brief.docx, Report.docx, etc.

## Beispiel-Workflow

1. **Health Check**:
   ```
   GET http://localhost:8000/health
   GET http://localhost:3001/health
   ```

2. **API Key erstellen** (Admin):
   ```
   POST http://localhost:3001/api/admin/keys
   Header: X-Admin-Key: ***REMOVED***%
   ```

3. **Datei extrahieren**:
   ```
   POST http://localhost:8000/api/extract
   Body: multipart/form-data
   - file: Lebenslauf_Deutsch.pdf
   - apiKey: <your-key>
   - extractionType: full
   ```

4. **History abrufen**:
   ```
   GET http://localhost:3001/api/extractions
   Header: X-API-Key: <your-key>
   ```

## Unterstützte Dateitypen

- **PDF**: application/pdf
- **DOCX**: application/vnd.openxmlformats-officedocument.wordprocessingml.document
- **Images**: image/png, image/jpeg, image/jpg, image/tiff

**Max. Dateigröße**: 10 MB
