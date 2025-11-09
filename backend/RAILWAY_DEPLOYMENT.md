# 🚂 Railway Deployment - Node.js Backend

Diese Anleitung zeigt, wie du den **Node.js Backend Service** auf Railway deployen kannst.

## Voraussetzungen

- [Railway CLI](https://docs.railway.app/develop/cli) installiert
- MongoDB Atlas Account mit Cluster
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

## Schritt 3: Neues Railway Projekt erstellen

```bash
cd backend
railway init
```

Wähle:
- **"Create a new project"**
- Projektname: `ocr-backend` (oder dein eigener Name)

## Schritt 4: Environment Variables setzen

### 4.1 MongoDB Connection String

```bash
railway variables set MONGODB_URI="mongodb+srv://zurd46:***REMOVED***@zurdai.ffk5loc.mongodb.net/zurdocr?retryWrites=true&w=majority&appName=ZurdAI"
```

### 4.2 Security Secrets generieren

**Wichtig**: Generiere sichere, zufällige Secrets!

```bash
# Windows (PowerShell)
railway variables set ADMIN_SECRET="$(node -e \"console.log(require('crypto').randomBytes(32).toString('hex'))\")"
railway variables set API_KEY_SECRET="$(node -e \"console.log(require('crypto').randomBytes(32).toString('hex'))\")"
railway variables set INTERNAL_SECRET="$(node -e \"console.log(require('crypto').randomBytes(32).toString('hex'))\")"

# macOS/Linux/Git Bash
railway variables set ADMIN_SECRET="$(openssl rand -hex 32)"
railway variables set API_KEY_SECRET="$(openssl rand -hex 32)"
railway variables set INTERNAL_SECRET="$(openssl rand -hex 32)"
```

⚠️ **SPEICHERE** diese Secrets sicher! Du brauchst `INTERNAL_SECRET` auch für den API Service!

### 4.3 Weitere Konfiguration

```bash
railway variables set NODE_ENV="production"
railway variables set PORT="3000"
railway variables set ALLOWED_ORIGINS="https://your-api-url.railway.app"
railway variables set RATE_LIMIT_WINDOW_MS="900000"
railway variables set RATE_LIMIT_MAX_REQUESTS="100"
```

## Schritt 5: Deployment

```bash
railway up
```

## Schritt 6: Domain erhalten

```bash
railway domain
```

Notiere die URL, z.B.: `https://ocr-backend-production.up.railway.app`

Diese URL muss im API Service als `BACKEND_URL` gesetzt werden!

## Schritt 7: API Service aktualisieren

Gehe zurück zum API Service und setze die Backend URL:

```bash
cd ../api
railway link  # Wähle dein API Projekt
railway variables set BACKEND_URL="https://ocr-backend-production.up.railway.app"
```

## Schritt 8: INTERNAL_SECRET synchronisieren

⚠️ **WICHTIG**: Beide Services müssen das gleiche `INTERNAL_SECRET` haben!

```bash
# Im API Ordner
cd ../api
railway variables set INTERNAL_SECRET="<das_gleiche_secret_vom_backend>"
```

## Schritt 9: Ersten API Key erstellen

```bash
# Hole dein ADMIN_SECRET
railway variables | grep ADMIN_SECRET

# Erstelle API Key (ersetze <admin-secret> und <backend-url>)
curl -X POST https://<backend-url>/api/admin/keys \
  -H "X-Admin-Key: <admin-secret>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test API Key",
    "description": "Erster Test-Schlüssel"
  }'

# Response enthält den API Key - SPEICHERE IHN!
```

## Environment Variables Übersicht

| Variable | Beschreibung | Beispiel |
|----------|--------------|----------|
| `MONGODB_URI` | MongoDB Atlas Connection String | `mongodb+srv://...` |
| `ADMIN_SECRET` | Secret für Admin-Endpoints | `abc123...` |
| `API_KEY_SECRET` | Secret für API Key Hashing | `def456...` |
| `INTERNAL_SECRET` | Secret für API-Backend Kommunikation | `ghi789...` |
| `NODE_ENV` | Environment | `production` |
| `PORT` | Port | `3000` |
| `ALLOWED_ORIGINS` | CORS Origins (komma-separiert) | `https://api.railway.app` |

## Service testen

```bash
# Health Check
curl https://your-backend-url.railway.app/health

# Stats abrufen (mit Admin Key)
curl https://your-backend-url.railway.app/api/admin/stats \
  -H "X-Admin-Key: your_admin_secret"
```

## MongoDB Atlas konfigurieren

1. Gehe zu [MongoDB Atlas](https://cloud.mongodb.com)
2. **Network Access** → Add IP Address → **Allow Access from Anywhere** (0.0.0.0/0)
   - Railway nutzt dynamische IPs, daher muss der Zugriff von überall erlaubt sein
3. **Database Access** → Stelle sicher, dass dein User die richtigen Rechte hat

## Logs anzeigen

```bash
railway logs
```

## Deployment aktualisieren

```bash
git add .
git commit -m "Update Backend"
railway up
```

## Troubleshooting

### Problem: "MongoDB connection failed"

**Lösung**:
1. Überprüfe MongoDB Atlas Network Access (0.0.0.0/0 erlaubt?)
2. Teste Connection String lokal
3. Überprüfe User-Rechte in MongoDB Atlas

```bash
# Test mit Node.js
node -e "require('mongoose').connect('YOUR_MONGODB_URI').then(() => console.log('✓ Connected')).catch(e => console.error('✗ Error:', e.message))"
```

### Problem: "Admin access denied"

**Lösung**: Überprüfe ob `ADMIN_SECRET` korrekt gesetzt ist:
```bash
railway variables | grep ADMIN_SECRET
```

### Problem: API kann Backend nicht erreichen

**Lösung**:
1. Überprüfe ob `BACKEND_URL` in API Service korrekt ist
2. Stelle sicher, dass `INTERNAL_SECRET` in beiden Services identisch ist
3. Prüfe Backend Logs: `railway logs`

### Problem: "Rate limit exceeded"

**Lösung**: Erhöhe die Rate Limits:
```bash
railway variables set RATE_LIMIT_MAX_REQUESTS="200"
```

## API Key Management

### Neuen Key erstellen

```bash
curl -X POST https://your-backend-url.railway.app/api/admin/keys \
  -H "X-Admin-Key: your_admin_secret" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Production Key",
    "description": "Für Production Use",
    "rateLimit": {
      "maxRequests": 1000,
      "windowMs": 900000
    }
  }'
```

### Alle Keys auflisten

```bash
curl https://your-backend-url.railway.app/api/admin/keys \
  -H "X-Admin-Key: your_admin_secret"
```

### Key deaktivieren

```bash
curl -X DELETE https://your-backend-url.railway.app/api/admin/keys/<key-id> \
  -H "X-Admin-Key: your_admin_secret"
```

## Monitoring

### Statistiken abrufen

```bash
curl https://your-backend-url.railway.app/api/admin/stats \
  -H "X-Admin-Key: your_admin_secret"
```

### Railway Dashboard

```bash
railway open
```

## Backup & Disaster Recovery

### MongoDB Atlas Backups

1. Gehe zu MongoDB Atlas Dashboard
2. Wähle Cluster → Backup
3. Aktiviere **Continuous Backups** oder **Cloud Backup Snapshots**
4. Konfiguriere Backup-Schedule (z.B. täglich)

### Secrets sichern

⚠️ **WICHTIG**: Speichere alle Secrets an einem sicheren Ort!

```bash
# Exportiere alle Environment Variables
railway variables > railway-secrets-backup.txt

# NIEMALS in Git committen!
```

## Skalierung

Railway skaliert automatisch, aber du kannst Limits setzen:

1. Railway Dashboard öffnen
2. Settings → Resources
3. Memory/CPU Limits anpassen

## Kosten optimieren

- **Free Tier**: $5 monatliches Guthaben
- **Pro Plan**: $20/Monat für mehr Ressourcen
- **Tipp**: Nutze sleep mode für Development-Umgebungen

## Production Checklist

- [ ] MongoDB Atlas Backups aktiviert
- [ ] Alle Secrets gesichert
- [ ] CORS Origins korrekt konfiguriert
- [ ] Rate Limits angepasst
- [ ] Health Checks funktionieren
- [ ] Logs werden geprüft
- [ ] API Keys erstellt und getestet
- [ ] `INTERNAL_SECRET` in beiden Services identisch

## Support

- Railway Docs: https://docs.railway.app
- MongoDB Atlas Docs: https://docs.atlas.mongodb.com

---

**Zurück zur**: [API Railway Deployment](../api/RAILWAY_DEPLOYMENT.md) | **Weiter zu**: [Hauptdokumentation](../README.md)
