# 🚂 Railway Deployment - FastAPI OCR Service

Diese Anleitung zeigt, wie du den **FastAPI OCR Service** auf Railway deployen kannst.

## Voraussetzungen

- [Railway CLI](https://docs.railway.app/develop/cli) installiert
- [Together AI API Key](https://api.together.xyz/)
- GitHub Account
- Railway Account

## Schritt 1: Railway CLI installieren

```bash
# Windows (PowerShell)
iwr https://railway.app/install.ps1 | iex

# macOS/Linux
curl -fsSL https://railway.app/install.sh | sh
```

## Schritt 2: Railway Login

```bash
railway login
```

Dies öffnet deinen Browser für die Authentifizierung.

## Schritt 3: Neues Railway Projekt erstellen

```bash
cd api
railway init
```

Wähle:
- **"Create a new project"**
- Projektname: `ocr-api` (oder dein eigener Name)

## Schritt 4: Environment Variables setzen

### 4.1 Together AI API Key

```bash
railway variables set TOGETHER_API_KEY="your_together_api_key_here"
```

### 4.2 Backend URL

⚠️ **WICHTIG**: Setze diese Variable NACH dem Backend-Deployment und ersetze mit der echten Backend URL!

```bash
railway variables set BACKEND_URL="https://your-backend-url.railway.app"
```

### 4.3 Weitere Konfiguration

```bash
railway variables set API_ENV="production"
railway variables set API_HOST="0.0.0.0"
railway variables set API_PORT="8000"
railway variables set MAX_FILE_SIZE_MB="10"
railway variables set OCR_MODEL="meta-llama/Llama-Vision-Free"
```

## Schritt 5: Deployment

```bash
railway up
```

Der Build-Prozess startet automatisch. Railway nutzt das `Dockerfile` im API-Ordner.

## Schritt 6: Domain erhalten

Nach erfolgreichem Deployment:

```bash
railway domain
```

Dies gibt dir die öffentliche URL, z.B.: `https://ocr-api-production.up.railway.app`

## Schritt 7: Service testen

```bash
# Health Check
curl https://your-api-url.railway.app/health

# Sollte zurückgeben:
# {
#   "status": "healthy",
#   "timestamp": "...",
#   "service": "OCR Extraction API",
#   "version": "1.0.0"
# }
```

## Environment Variables Übersicht

| Variable | Beschreibung | Beispiel |
|----------|--------------|----------|
| `TOGETHER_API_KEY` | Together AI API Schlüssel | `abc123...` |
| `BACKEND_URL` | URL des Backend Services | `https://backend.railway.app` |
| `API_ENV` | Environment (production/development) | `production` |
| `API_PORT` | Port (wird von Railway überschrieben) | `8000` |
| `MAX_FILE_SIZE_MB` | Max. Upload-Größe in MB | `10` |
| `OCR_MODEL` | Together AI Model | `meta-llama/Llama-Vision-Free` |

## Logs anzeigen

```bash
railway logs
```

## Deployment aktualisieren

Nach Code-Änderungen:

```bash
git add .
git commit -m "Update API"
railway up
```

## Troubleshooting

### Problem: Build schlägt fehl

**Lösung**: Überprüfe die Logs:
```bash
railway logs --build
```

### Problem: Service startet nicht

**Lösung**:
1. Überprüfe ob alle Environment Variables gesetzt sind:
```bash
railway variables
```

2. Logs prüfen:
```bash
railway logs
```

### Problem: "Together AI API Error"

**Lösung**: Überprüfe ob `TOGETHER_API_KEY` korrekt gesetzt ist und gültig ist.

### Problem: "Backend connection failed"

**Lösung**:
1. Stelle sicher, dass der Backend Service deployed ist
2. Aktualisiere `BACKEND_URL` mit der korrekten URL
3. Setze `INTERNAL_SECRET` in beiden Services auf den gleichen Wert

## Wichtige Hinweise

⚠️ **Reihenfolge**: Deploy ZUERST das Backend, dann die API!

🔐 **Secrets**: Nutze Railway's Secret Management - keine Secrets im Code!

💰 **Kosten**: Railway hat ein kostenloses Kontingent, danach pay-as-you-go

🔄 **Auto-Deploy**: Verbinde mit GitHub für automatisches Deployment bei Commits

## Railway Dashboard

Zugriff auf Dashboard:
```bash
railway open
```

Oder direkt: https://railway.app/dashboard

## Verknüpfung mit GitHub (Optional)

Für automatisches Deployment bei Git Push:

1. Gehe zum Railway Dashboard
2. Wähle dein Projekt
3. Settings → Connect to GitHub
4. Wähle Repository und Branch

## Support

- Railway Docs: https://docs.railway.app
- Together AI Docs: https://docs.together.ai

---

**Nächster Schritt**: Siehe [Backend Railway Deployment](../backend/RAILWAY_DEPLOYMENT.md)
