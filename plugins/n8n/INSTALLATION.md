# ZurdOCR n8n Node - Installationsanleitung

Diese Anleitung führt Sie durch die Installation und Konfiguration des ZurdOCR n8n Nodes.

## Voraussetzungen

1. **n8n Installation** (Version 0.200.0 oder höher)
2. **ZurdOCR Backend** läuft und ist erreichbar
3. **Node.js** Version 18 oder höher (für manuelle Installation)

## Installation

### Methode 1: Über n8n Community Nodes (Empfohlen)

1. Öffnen Sie Ihre n8n Instanz
2. Navigieren Sie zu **Settings** → **Community Nodes**
3. Klicken Sie auf **Install**
4. Geben Sie `n8n-nodes-zurdocr` ein
5. Klicken Sie auf **Install**
6. Bestätigen Sie die Sicherheitswarnung
7. Warten Sie, bis die Installation abgeschlossen ist
8. Starten Sie n8n neu

### Methode 2: Manuelle Installation (NPM)

Für lokale n8n Installation:

```bash
# In das n8n Verzeichnis wechseln
cd ~/.n8n

# Node installieren
npm install n8n-nodes-zurdocr

# n8n neu starten
n8n start
```

### Methode 3: Docker Installation

#### Option A: Docker Compose (n8n + ZurdOCR)

Erstellen Sie eine `docker-compose.yml`:

```yaml
version: '3.8'

services:
  n8n:
    image: n8nio/n8n
    ports:
      - "5678:5678"
    environment:
      - N8N_CUSTOM_EXTENSIONS=/data/custom-extensions
    volumes:
      - n8n_data:/home/node/.n8n
      - ./plugins/n8n:/data/custom-extensions/n8n-nodes-zurdocr
    depends_on:
      - zurdocr
    networks:
      - zurdocr_network

  zurdocr:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - API_KEY=your-secure-api-key
      - UPLOAD_DIR=/app/uploads
    volumes:
      - ./backend/uploads:/app/uploads
    networks:
      - zurdocr_network

volumes:
  n8n_data:

networks:
  zurdocr_network:
```

Starten Sie die Services:

```bash
docker-compose up -d
```

#### Option B: Bestehendes n8n Container erweitern

Erstellen Sie ein Dockerfile:

```dockerfile
FROM n8nio/n8n

USER root

# Node installieren
RUN cd /usr/local/lib/node_modules/n8n && \
    npm install n8n-nodes-zurdocr

USER node
```

Bauen und starten Sie das Image:

```bash
docker build -t n8n-with-zurdocr .
docker run -d -p 5678:5678 n8n-with-zurdocr
```

### Methode 4: Entwicklungsmodus

Für Entwicklung und Testing:

```bash
# Repository klonen
cd plugins/n8n

# Dependencies installieren
npm install

# Node bauen
npm run build

# Zu n8n Custom Nodes Verzeichnis linken
ln -s $(pwd) ~/.n8n/custom

# n8n im Entwicklungsmodus starten
cd ~/.n8n
n8n start
```

## ZurdOCR Backend Setup

### Lokale Installation

```bash
cd backend

# Python Virtual Environment erstellen
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Dependencies installieren
pip install -r requirements.txt

# Umgebungsvariablen konfigurieren
cp .env.example .env
# .env bearbeiten und API_KEY setzen

# Server starten
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Docker Installation

```bash
cd backend
docker-compose up -d
```

Der Backend-Service ist dann unter `http://localhost:8000` erreichbar.

## Credentials Konfiguration

1. Öffnen Sie n8n und navigieren Sie zu **Credentials**
2. Klicken Sie auf **+ Add Credential**
3. Suchen Sie nach "ZurdOCR API"
4. Füllen Sie die Felder aus:
   - **API Key**: Ihr API-Schlüssel (aus der Backend `.env` Datei)
   - **Base URL**: `http://localhost:8000` (oder Ihre Backend-URL)
5. Klicken Sie auf **Test** um die Verbindung zu prüfen
6. Klicken Sie auf **Save**

### Credentials für verschiedene Umgebungen

#### Lokales Development
```
API Key: dev-api-key-12345
Base URL: http://localhost:8000
```

#### Docker Compose (interne Netzwerke)
```
API Key: your-secure-api-key
Base URL: http://zurdocr:8000
```

#### Produktions-Server
```
API Key: prod-secure-key-xyz789
Base URL: https://zurdocr.ihre-domain.de
```

## Verifizierung der Installation

### 1. Node ist sichtbar

1. Erstellen Sie einen neuen Workflow in n8n
2. Klicken Sie auf **+** um einen Node hinzuzufügen
3. Suchen Sie nach "ZurdOCR"
4. Der Node sollte in den Suchergebnissen erscheinen

### 2. Credentials funktionieren

1. Fügen Sie einen ZurdOCR Node hinzu
2. Wählen Sie Ihre Credentials aus
3. Der Node sollte sich ohne Fehler konfigurieren lassen

### 3. Einfacher Test-Workflow

Erstellen Sie einen Test-Workflow:

```
[Manual Trigger] → [HTTP Request] → [ZurdOCR]
```

1. **Manual Trigger**: Manueller Start
2. **HTTP Request**:
   - Method: GET
   - URL: https://via.placeholder.com/500x200/000000/FFFFFF?text=Test+OCR+Text
   - Response Format: File
3. **ZurdOCR**:
   - Credentials: Ihre ZurdOCR Credentials
   - Resource: OCR
   - Operation: Process Image
   - Input Type: Binary Data
   - Binary Property: data

Führen Sie den Workflow aus. Sie sollten erkannten Text zurückbekommen.

## Troubleshooting

### Node erscheint nicht in n8n

**Lösung:**
```bash
# Installation prüfen
cd ~/.n8n
npm list n8n-nodes-zurdocr

# n8n neu starten
n8n restart
```

### "Connection refused" Fehler

**Mögliche Ursachen:**
- Backend läuft nicht
- Falsche Base URL
- Firewall blockiert Port 8000

**Lösung:**
```bash
# Backend-Status prüfen
curl http://localhost:8000/health

# Falls nicht erreichbar, Backend starten
cd backend
docker-compose up -d
# oder
uvicorn main:app --host 0.0.0.0 --port 8000
```

### "Invalid API Key" Fehler

**Lösung:**
- Prüfen Sie den API Key in der Backend `.env` Datei
- Stellen Sie sicher, dass der gleiche Key in den n8n Credentials verwendet wird
- Backend neu starten nach Änderungen

### TypeScript Build Fehler

**Lösung:**
```bash
cd plugins/n8n

# Node modules neu installieren
rm -rf node_modules package-lock.json
npm install

# Neu bauen
npm run build
```

### Docker Permission Fehler

**Lösung:**
```bash
# Ordner-Berechtigungen setzen
chmod -R 755 plugins/n8n
chown -R 1000:1000 plugins/n8n
```

## Updates

### Community Node Update

```bash
cd ~/.n8n
npm update n8n-nodes-zurdocr
n8n restart
```

### Entwicklungsversion Update

```bash
cd plugins/n8n
git pull
npm install
npm run build
```

## Deinstallation

### Community Node

```bash
cd ~/.n8n
npm uninstall n8n-nodes-zurdocr
n8n restart
```

### Manuelle Installation

```bash
rm -rf ~/.n8n/custom/n8n-nodes-zurdocr
n8n restart
```

## Nächste Schritte

1. Lesen Sie die [README.md](README.md) für Nutzungsbeispiele
2. Erstellen Sie Ihren ersten Workflow
3. Testen Sie verschiedene Sprachen und Dokumenttypen
4. Erforschen Sie die strukturierte Datenextraktion

## Support

Bei Problemen:
1. Prüfen Sie die n8n Logs: `~/.n8n/logs/`
2. Prüfen Sie die Backend Logs: `docker-compose logs -f zurdocr`
3. Erstellen Sie ein Issue auf GitHub
4. Fragen Sie in der n8n Community
