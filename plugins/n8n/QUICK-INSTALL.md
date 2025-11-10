# ZurdOCR n8n Plugin - Schnellinstallation für lokales Docker n8n

## Einfachste Methode: Plugin in laufendes n8n kopieren

### 1. Plugin bauen (falls noch nicht geschehen)

```bash
cd C:\GitHub\ZurdOCR\plugins\n8n
npm install
npm run build
```

### 2. Plugin in n8n Docker-Container kopieren

```powershell
# Custom Extensions Verzeichnis im Container erstellen
docker exec n8n mkdir -p /home/node/.n8n/custom

# Plugin-Dateien kopieren
docker cp C:\GitHub\ZurdOCR\plugins\n8n\dist\. n8n:/home/node/.n8n/custom/
docker cp C:\GitHub\ZurdOCR\plugins\n8n\package.json n8n:/home/node/.n8n/custom/package.json
```

### 3. Dependencies im Container installieren

```powershell
docker exec n8n sh -c "cd /home/node/.n8n/custom && npm install --production"
```

### 4. n8n neu starten

```powershell
docker restart n8n
```

### 5. Fertig!

Öffnen Sie http://localhost:5678 und suchen Sie nach "ZurdOCR" beim Hinzufügen eines neuen Nodes.

## Credentials einrichten

1. In n8n: **Credentials** → **+ Add Credential**
2. Suchen: **ZurdOCR API**
3. Konfigurieren:
   - **API Key**: Ihr Backend API-Key
   - **Base URL**: `http://host.docker.internal:8000` (für Backend auf Host-System)
   - oder `http://localhost:8000` je nach Docker-Netzwerk
4. **Test** → **Save**

## Updates installieren

Wenn Sie Änderungen am Plugin vornehmen:

```powershell
cd C:\GitHub\ZurdOCR\plugins\n8n
npm run build
docker cp dist\. n8n:/home/node/.n8n/custom/
docker restart n8n
```

## Troubleshooting

### Plugin erscheint nicht

```powershell
# Prüfen ob Dateien kopiert wurden
docker exec n8n ls -la /home/node/.n8n/custom/

# n8n Logs prüfen
docker logs n8n
```

### Backend nicht erreichbar

Base URL in Credentials anpassen:
- Windows Host: `http://host.docker.internal:8000`
- Linux Host: `http://172.17.0.1:8000`
- Gleiches Docker-Netzwerk: `http://backend-container-name:8000`
