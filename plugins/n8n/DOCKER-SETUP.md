# ZurdOCR n8n Plugin - Docker Setup

Diese Anleitung erklärt, wie Sie das ZurdOCR Plugin in einem Docker-basierten n8n verwenden.

## Quick Start (Empfohlen)

### 1. Plugin bauen

```bash
cd plugins/n8n
npm install
npm run build
```

### 2. Docker Compose starten

Vom Root-Verzeichnis des Projekts:

```bash
# Mit dem mitgelieferten Docker Compose
docker-compose -f docker-compose.n8n.yml up -d

# Logs verfolgen
docker-compose -f docker-compose.n8n.yml logs -f
```

### 3. n8n öffnen

Öffnen Sie: http://localhost:5678

### 4. Credentials konfigurieren

1. In n8n: **Credentials** → **+ Add Credential**
2. Suchen Sie nach **ZurdOCR API**
3. Konfigurieren Sie:
   - **API Key**: `zurdocr-dev-key-123456` (oder Ihr eigener Key aus `.env`)
   - **Base URL**: `http://zurdocr-backend:8000`
4. Klicken Sie auf **Test** und dann **Save**

## Methode 2: Bestehendes n8n Docker erweitern

Wenn Sie bereits ein laufendes n8n Docker-Container haben:

### Option A: Volume Mount (Einfach)

Stoppen Sie Ihren Container und starten Sie ihn mit zusätzlichen Volumes neu:

```bash
docker run -d \
  --name n8n \
  -p 5678:5678 \
  -e N8N_CUSTOM_EXTENSIONS=/data/custom \
  -v n8n_data:/home/node/.n8n \
  -v /c/GitHub/ZurdOCR/plugins/n8n/dist:/data/custom/n8n-nodes-zurdocr:ro \
  -v /c/GitHub/ZurdOCR/plugins/n8n/package.json:/data/custom/n8n-nodes-zurdocr/package.json:ro \
  --network zurdocr_network \
  n8nio/n8n
```

### Option B: Custom Docker Image

Erstellen Sie ein eigenes Image mit dem Plugin:

```dockerfile
FROM n8nio/n8n:latest

USER root

# Kopiere das gebaute Plugin
COPY --chown=node:node plugins/n8n/dist /usr/local/lib/node_modules/n8n/node_modules/n8n-nodes-zurdocr
COPY --chown=node:node plugins/n8n/package.json /usr/local/lib/node_modules/n8n/node_modules/n8n-nodes-zurdocr/package.json

# Installiere Plugin-Dependencies
WORKDIR /usr/local/lib/node_modules/n8n/node_modules/n8n-nodes-zurdocr
RUN npm install --production

USER node
WORKDIR /home/node
```

Bauen und starten:

```bash
# Image bauen
docker build -t n8n-zurdocr:latest -f plugins/n8n/Dockerfile.n8n .

# Container starten
docker run -d \
  --name n8n-zurdocr \
  -p 5678:5678 \
  -v n8n_data:/home/node/.n8n \
  --network zurdocr_network \
  n8n-zurdocr:latest
```

## Methode 3: Plugin in laufenden Container installieren

Wenn Sie das Plugin in einen bereits laufenden Container installieren möchten:

```bash
# Plugin-Verzeichnis in Container kopieren
docker cp plugins/n8n/dist n8n:/data/custom/n8n-nodes-zurdocr
docker cp plugins/n8n/package.json n8n:/data/custom/n8n-nodes-zurdocr/package.json

# In Container einloggen und Dependencies installieren
docker exec -it n8n sh
cd /data/custom/n8n-nodes-zurdocr
npm install --production
exit

# n8n Container neu starten
docker restart n8n
```

## Entwicklungsmodus mit Docker

Für aktive Entwicklung mit automatischem Rebuild:

### 1. Erstellen Sie einen Development Docker Compose

```yaml
version: '3.8'

services:
  n8n-dev:
    image: n8nio/n8n:latest
    ports:
      - "5678:5678"
    environment:
      - N8N_CUSTOM_EXTENSIONS=/data/custom
    volumes:
      - n8n_dev_data:/home/node/.n8n
      # Live-Sync des Build-Outputs
      - ./plugins/n8n/dist:/data/custom/n8n-nodes-zurdocr
      - ./plugins/n8n/package.json:/data/custom/n8n-nodes-zurdocr/package.json
      - ./plugins/n8n/node_modules:/data/custom/n8n-nodes-zurdocr/node_modules
    networks:
      - zurdocr_network
    command: n8n start

volumes:
  n8n_dev_data:

networks:
  zurdocr_network:
    external: true
```

### 2. Watch-Modus für automatisches Kompilieren

In einem separaten Terminal:

```bash
cd plugins/n8n
npm run dev  # Startet TypeScript im Watch-Modus
```

### 3. Nach Code-Änderungen

```bash
# n8n Container neu starten, um Änderungen zu laden
docker restart n8n-dev
```

## Umgebungsvariablen

Erstellen Sie eine `.env` Datei im Root-Verzeichnis:

```env
# ZurdOCR Backend
API_KEY=your-secure-api-key-here
USE_GPU=false
LOG_LEVEL=INFO

# n8n
N8N_BASIC_AUTH_ACTIVE=false
N8N_HOST=localhost
N8N_PORT=5678
```

## Verifizierung

### 1. Container-Status prüfen

```bash
docker-compose -f docker-compose.n8n.yml ps
```

Alle Services sollten "Up" sein.

### 2. Backend Health Check

```bash
curl http://localhost:8000/health
```

Erwartete Antwort:
```json
{"status": "healthy"}
```

### 3. n8n Node verfügbar

1. Öffnen Sie http://localhost:5678
2. Erstellen Sie einen neuen Workflow
3. Klicken Sie auf **+** um einen Node hinzuzufügen
4. Suchen Sie nach "ZurdOCR"
5. Der Node sollte erscheinen

### 4. Test-Workflow ausführen

Erstellen Sie einen einfachen Workflow:

```
[Manual Trigger] → [HTTP Request] → [ZurdOCR]
```

1. **HTTP Request**:
   - Method: GET
   - URL: https://via.placeholder.com/600x200/0066cc/FFFFFF?text=Test+Document
   - Response Format: File

2. **ZurdOCR**:
   - Resource: OCR
   - Operation: Process Image
   - Input Type: Binary Data
   - Language: Auto Detect

Führen Sie den Workflow aus. Sie sollten Text-Ergebnisse sehen.

## Troubleshooting

### Plugin wird nicht erkannt

```bash
# Logs prüfen
docker-compose -f docker-compose.n8n.yml logs n8n

# In Container einloggen und prüfen
docker exec -it n8n_with_zurdocr sh
ls -la /data/custom/n8n-nodes-zurdocr
```

### Backend nicht erreichbar

```bash
# Netzwerk prüfen
docker network ls
docker network inspect zurdocr_network

# Backend-Container prüfen
docker-compose -f docker-compose.n8n.yml logs zurdocr-backend

# Von n8n Container aus Backend testen
docker exec -it n8n_with_zurdocr sh
wget -O- http://zurdocr-backend:8000/health
```

### Container neu bauen

```bash
# Alles stoppen
docker-compose -f docker-compose.n8n.yml down

# Images neu bauen
docker-compose -f docker-compose.n8n.yml build --no-cache

# Neu starten
docker-compose -f docker-compose.n8n.yml up -d
```

### Plugin aktualisieren

```bash
# Plugin neu bauen
cd plugins/n8n
npm run build

# Container neu starten (lädt neue Dateien)
docker-compose -f docker-compose.n8n.yml restart n8n
```

## Produktions-Deployment

Für Produktion beachten Sie:

### 1. Secrets sicher verwalten

Verwenden Sie Docker Secrets oder externe Secret-Manager:

```yaml
services:
  zurdocr-backend:
    environment:
      - API_KEY_FILE=/run/secrets/api_key
    secrets:
      - api_key

secrets:
  api_key:
    file: ./secrets/api_key.txt
```

### 2. Persistente Volumes

```yaml
volumes:
  n8n_data:
    driver: local
    driver_opts:
      type: none
      o: bind
      device: /path/to/persistent/storage/n8n
```

### 3. Reverse Proxy (Nginx/Traefik)

```yaml
services:
  n8n:
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.n8n.rule=Host(`n8n.yourdomain.com`)"
      - "traefik.http.routers.n8n.tls=true"
      - "traefik.http.routers.n8n.tls.certresolver=letsencrypt"
```

### 4. Resource Limits

```yaml
services:
  n8n:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '1'
          memory: 1G
```

## Weiterführende Links

- [n8n Docker Documentation](https://docs.n8n.io/hosting/installation/docker/)
- [n8n Custom Nodes](https://docs.n8n.io/integrations/creating-nodes/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
