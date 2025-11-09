# 📬 Postman Setup Guide

## 🚀 Schnellstart

### 1. Postman Collection importieren

1. Öffne **Postman**
2. Klicke auf **"Import"**
3. Wähle die Datei: `ZurdOCR.postman_collection.json`
4. Collection wird importiert ✅

### 2. Collection Variables prüfen

Nach dem Import, öffne die Collection Settings:

1. Rechtsklick auf **"ZurdOCR API"** Collection
2. Wähle **"Edit"**
3. Gehe zum Tab **"Variables"**

**Wichtig**: Die Variables sind bereits vorkonfiguriert:

| Variable | Initial Value | Current Value |
|----------|--------------|---------------|
| `api_url` | `http://localhost:8000` | `http://localhost:8000` |
| `backend_url` | `http://localhost:3001` | `http://localhost:3001` |
| `admin_secret` | `***REMOVED***%` | `***REMOVED***%` |
| `api_key` | `YOUR_API_KEY_HERE` | _(wird automatisch gesetzt)_ |

### 3. API Key generieren

**Schritt 1**: Führe den Request aus:
```
Admin → Create API Key
```

**Schritt 2**: Der API Key wird **automatisch** in die Variable `api_key` gespeichert! ✨

**Schritt 3**: Prüfe in Collection Variables ob `api_key` gesetzt ist

### 4. Datei hochladen

**Vorbereitung**:
1. Kopiere deine PDF-Datei (z.B. `Lebenslauf_Deutsch.pdf`) nach:
   ```
   C:\GitHub\ZurdOCR\test-files\
   ```

**In Postman**:
1. Gehe zu: `OCR Extraction → Extract Text from PDF`
2. Im **Body** Tab:
   - Bei `file` → Klicke **"Select Files"**
   - Wähle deine PDF-Datei aus
   - `apiKey` ist bereits auf `{{api_key}}` gesetzt ✅
   - `extractionType` ist bereits auf `full` gesetzt ✅
3. Klicke **"Send"** 🚀

## 📖 Workflow-Beispiel

### Kompletter Test-Workflow:

1. **Health Checks** (optional):
   - `Health Checks → API Health Check`
   - `Health Checks → Backend Health Check`

2. **API Key erstellen**:
   - `Admin → Create API Key`
   - ✅ Key wird automatisch gespeichert

3. **Text aus PDF extrahieren**:
   - `OCR Extraction → Extract Text from PDF`
   - Datei auswählen → Send
   - Response enthält extrahierten Text + Metadata

4. **Extraction History abrufen**:
   - `Extraction History → Get All Extractions`
   - Zeigt alle deine Extraktionen

5. **Statistiken ansehen** (Admin):
   - `Admin → Get Statistics`
   - Zeigt Gesamt-Statistiken

## 🔧 Troubleshooting

### Problem: "API key required"

**Lösung**:
1. Erstelle zuerst einen API Key: `Admin → Create API Key`
2. Prüfe ob Variable gesetzt ist: Collection → Edit → Variables → `api_key`

### Problem: "Admin access denied"

**Lösung**:
1. Prüfe `admin_secret` in Variables: sollte `***REMOVED***%` sein
2. Prüfe .env Datei: `ADMIN_SECRET=***REMOVED***%`

### Problem: "File too large"

**Lösung**:
- Max. Dateigröße: **10 MB**
- Nutze kleinere Dateien oder passe `MAX_FILE_SIZE_MB` in `.env` an

### Problem: "Connection refused"

**Lösung**:
1. Stelle sicher, dass Docker läuft:
   ```powershell
   docker-compose ps
   ```
2. Starte Services neu:
   ```powershell
   docker-compose up
   ```

## 📝 Environment Variables (Optional)

Falls du verschiedene Umgebungen nutzen möchtest (Development, Production):

### Development Environment:
```json
{
  "api_url": "http://localhost:8000",
  "backend_url": "http://localhost:3001",
  "admin_secret": "***REMOVED***%"
}
```

### Production Environment (Railway):
```json
{
  "api_url": "https://your-api.railway.app",
  "backend_url": "https://your-backend.railway.app",
  "admin_secret": "your_production_admin_secret"
}
```

## 🎯 Unterstützte Dateitypen

| Typ | Extensions | MIME Type |
|-----|-----------|-----------|
| PDF | `.pdf` | `application/pdf` |
| Word | `.docx` | `application/vnd.openxmlformats-officedocument.wordprocessingml.document` |
| Bilder | `.png`, `.jpg`, `.jpeg`, `.tiff` | `image/png`, `image/jpeg`, `image/tiff` |

## 💡 Pro-Tipps

1. **Test Script**: Der "Create API Key" Request hat ein Test-Script, das den Key automatisch speichert
2. **Pre-request Scripts**: Nutze Pre-request Scripts für dynamische Daten
3. **Environments**: Erstelle separate Environments für Dev/Staging/Production
4. **Collection Runner**: Nutze den Collection Runner für automatisierte Tests

## 📚 Weitere Ressourcen

- **Swagger UI**: http://localhost:8000/docs (interaktive API Dokumentation)
- **ReDoc**: http://localhost:8000/redoc (alternative Dokumentation)
- **Backend Root**: http://localhost:3001/ (API Übersicht)

---

**Viel Erfolg! 🚀**
