# 🔍 ZurdOCR - Secure OCR Data Extraction API

Produktionsreife OCR-API mit **FastAPI (Python)** und **Express.js (Node.js)**, die Text aus PDFs, DOCX und Bildern extrahiert und alle Vorgänge sicher in MongoDB Atlas loggt.

## 🏗️ Architektur

Das Projekt besteht aus zwei separaten Services:

### 🐍 **API Service** (Python FastAPI)
- OCR-Verarbeitung mit **Together AI Vision Models**
- Unterstützt PDF, DOCX, PNG, JPG, JPEG, TIFF
- File Upload & Validation
- Extraktion und Preprocessing

### 🟢 **Backend Service** (Node.js Express)
- MongoDB Atlas Integration
- API Key Management & Authentication
- Extraction Logging mit Hashing
- Admin Dashboard & Statistics
- Rate Limiting & Security

```
┌─────────────────┐         ┌──────────────────┐         ┌─────────────────┐
│   Client        │────────▶│  FastAPI (8000)  │────────▶│  Together AI    │
│                 │         │  OCR Processing  │         │  Vision Model   │
└─────────────────┘         └──────────────────┘         └─────────────────┘
                                     │
                                     │ Log Extraction
                                     ▼
                            ┌──────────────────┐
                            │  Node.js (3000)  │
                            │  Backend         │
                            └──────────────────┘
                                     │
                                     ▼
                            ┌──────────────────┐
                            │  MongoDB Atlas   │
                            │  Database        │
                            └──────────────────┘
```

## 🎯 Features

### ✅ OCR & Extraktion
- ✨ **Multi-Format Support**: PDF, DOCX, PNG, JPG, JPEG, TIFF
- 🤖 **Together AI Integration**: State-of-the-art Vision Models
- 📄 **PDF Processing**: Text extraction + OCR für gescannte PDFs
- 📝 **DOCX Processing**: Paragraphen und Tabellen
- 🖼️ **Image Processing**: Preprocessing mit Pillow

### 🔐 Security
- 🔑 **API Key Authentication**: Sichere, gehashte Keys
- 🚫 **Rate Limiting**: Konfigurierbar pro API Key
- 🛡️ **Input Validation**: Joi & Pydantic
- 🔒 **Data Hashing**: IP-Adressen und API Keys werden gehasht
- 🌐 **CORS**: Konfigurierbare Origins
- 🔨 **Helmet**: Security Headers
- 💉 **MongoDB Sanitization**: Injection Prevention

### 📊 Logging & Analytics
- 📈 **Vollständiges Logging**: Jede Extraktion wird protokolliert
- ⏱️ **Performance Metrics**: Processing Time Tracking
- 📉 **Statistics Dashboard**: Admin Insights
- 🔍 **Query History**: Abruf vergangener Extraktionen
- ❌ **Error Tracking**: Failed Extraction Logs

### 🚀 Production Ready
- 🐳 **Docker & Docker Compose**: Containerized Deployment
- 🚂 **Railway Ready**: Deployment-Anleitungen inklusive
- 💪 **Health Checks**: Monitoring Endpoints
- 📝 **Structured Logging**: Morgan & Python Logging
- ♻️ **Graceful Shutdown**: Proper Cleanup

## 📁 Projektstruktur

```
ZurdOCR/
├── api/                          # FastAPI Service (Python)
│   ├── services/
│   │   ├── __init__.py
│   │   └── ocr_service.py       # Together AI OCR Logic
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── file_handler.py      # File Upload & Validation
│   │   └── backend_client.py    # Backend Communication
│   ├── uploads/                 # Temporary file storage
│   ├── config.py                # Configuration
│   ├── models.py                # Pydantic Models
│   ├── main.py                  # FastAPI Application
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── .env.example
│   └── RAILWAY_DEPLOYMENT.md    # Railway Guide (API)
│
├── backend/                      # Node.js Service
│   ├── src/
│   │   ├── config/
│   │   │   ├── database.js      # MongoDB Connection
│   │   │   └── index.js         # Config Management
│   │   ├── models/
│   │   │   ├── Extraction.js    # Extraction Log Model
│   │   │   └── ApiKey.js        # API Key Model
│   │   ├── middleware/
│   │   │   ├── auth.js          # Authentication
│   │   │   └── validation.js    # Request Validation
│   │   ├── routes/
│   │   │   ├── extraction.routes.js  # Extraction History
│   │   │   ├── internal.routes.js    # Internal Logging
│   │   │   └── admin.routes.js       # Admin & Stats
│   │   ├── utils/
│   │   │   └── crypto.js        # Hashing Utilities
│   │   └── server.js            # Express Server
│   ├── package.json
│   ├── Dockerfile
│   ├── .env.example
│   └── RAILWAY_DEPLOYMENT.md    # Railway Guide (Backend)
│
├── docker-compose.yml            # Docker Compose Setup
├── .env.example                  # Environment Variables
├── .gitignore
└── README.md                     # Diese Datei
```

## 🚀 Quick Start

### Voraussetzungen

- **Python 3.11+**
- **Node.js 20+**
- **Docker & Docker Compose** (optional)
- **Together AI API Key** → [Holen](https://api.together.xyz/)
- **MongoDB Atlas Account** → [Erstellen](https://www.mongodb.com/cloud/atlas/register)

### 1️⃣ Repository klonen

```bash
git clone https://github.com/yourusername/ZurdOCR.git
cd ZurdOCR
```

### 2️⃣ Environment Variables konfigurieren

```bash
# Root .env erstellen
cp .env.example .env

# Bearbeite .env und füge ein:
# - TOGETHER_API_KEY
# - MONGODB_URI
# - ADMIN_SECRET (generiere mit: openssl rand -hex 32)
# - API_KEY_SECRET (generiere mit: openssl rand -hex 32)
# - INTERNAL_SECRET (generiere mit: openssl rand -hex 32)
```

### 3️⃣ Mit Docker Compose starten (empfohlen)

```bash
docker-compose up --build
```

**Services verfügbar unter:**
- 🐍 FastAPI: http://localhost:8000
- 🟢 Backend: http://localhost:3000

### 4️⃣ Manuelles Setup (ohne Docker)

#### Backend starten

```bash
cd backend
npm install
cp .env.example .env
# Bearbeite .env
npm start
```

#### API starten

```bash
cd api
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Bearbeite .env
uvicorn main:app --reload --port 8000
```

## 📚 API Dokumentation

### 🔑 API Key erstellen (Admin)

Erstelle zuerst einen API Key:

```bash
curl -X POST http://localhost:3000/api/admin/keys \
  -H "X-Admin-Key: your_admin_secret" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Key",
    "description": "Für Testing"
  }'
```

**Response:**
```json
{
  "success": true,
  "apiKey": "abc123...",  // ⚠️ Speichere diesen Key!
  "warning": "Save this API key securely. It will not be shown again!"
}
```

### 📄 Text aus Dokument extrahieren

```bash
curl -X POST http://localhost:8000/api/extract \
  -H "X-API-Key: your_api_key" \
  -F "file=@document.pdf" \
  -F "apiKey=your_api_key" \
  -F "extractionType=full"
```

**Response:**
```json
{
  "success": true,
  "extracted_text": "Extrahierter Text...",
  "metadata": {
    "file_name": "abc-123.pdf",
    "original_file_name": "document.pdf",
    "file_size": 245678,
    "mime_type": "application/pdf",
    "page_count": 5
  },
  "extraction_id": "uuid-hier",
  "timestamp": "2025-01-09T10:30:00Z",
  "processing_time": 1234.56
}
```

### 📋 Extraction History abrufen

```bash
curl http://localhost:3000/api/extractions?page=1&limit=20 \
  -H "X-API-Key: your_api_key"
```

### 🔍 Einzelne Extraktion abrufen

```bash
curl http://localhost:3000/api/extractions/{extraction_id} \
  -H "X-API-Key: your_api_key"
```

### 📊 Statistiken abrufen (Admin)

```bash
curl http://localhost:3000/api/admin/stats \
  -H "X-Admin-Key: your_admin_secret"
```

**Response:**
```json
{
  "success": true,
  "data": {
    "extractions": {
      "total": 150,
      "last7Days": 42,
      "byStatus": {
        "success": 140,
        "failed": 10
      }
    },
    "apiKeys": {
      "active": 5,
      "total": 7,
      "inactive": 2
    },
    "performance": {
      "avgProcessingTimeMs": 1523.4
    }
  }
}
```

## 🧪 Testing

### FastAPI Tests

```bash
cd api
pytest tests/ -v
```

### Node.js Tests

```bash
cd backend
npm test
```

## 🚂 Railway Deployment

### Backend deployen (zuerst!)

Siehe detaillierte Anleitung: [backend/RAILWAY_DEPLOYMENT.md](backend/RAILWAY_DEPLOYMENT.md)

```bash
cd backend
railway init
railway variables set MONGODB_URI="..."
railway variables set ADMIN_SECRET="$(openssl rand -hex 32)"
railway variables set API_KEY_SECRET="$(openssl rand -hex 32)"
railway variables set INTERNAL_SECRET="$(openssl rand -hex 32)"
railway up
railway domain  # Notiere die URL!
```

### API deployen (danach!)

Siehe detaillierte Anleitung: [api/RAILWAY_DEPLOYMENT.md](api/RAILWAY_DEPLOYMENT.md)

```bash
cd api
railway init
railway variables set TOGETHER_API_KEY="your_key"
railway variables set BACKEND_URL="https://your-backend.railway.app"
railway variables set INTERNAL_SECRET="<same_as_backend>"
railway up
```

## 🔐 Security Best Practices

### ✅ Implementiert

- ✅ API Keys werden gehasht (SHA-256 + Salt)
- ✅ IP-Adressen werden gehasht
- ✅ Rate Limiting pro API Key
- ✅ Input Validation (Joi & Pydantic)
- ✅ File Type & Size Validation
- ✅ CORS mit Whitelist
- ✅ Helmet Security Headers
- ✅ MongoDB Injection Prevention
- ✅ Sichere Environment Variables
- ✅ Keine Secrets im Code

### ⚠️ Produktions-Empfehlungen

1. **Admin Authentication verbessern**
   - Aktuell: Einfaches Secret
   - Empfehlung: OAuth2, JWT mit Rollen

2. **API Key Rotation**
   - Implementiere automatische Expiration
   - Key Rotation Mechanismus

3. **File Encryption**
   - Verschlüssele Uploads at-rest
   - End-to-End Encryption

4. **Audit Logging**
   - Erweiterte Audit Trails
   - SIEM Integration

5. **DDoS Protection**
   - Cloudflare/AWS Shield
   - Advanced Rate Limiting

## 📊 Monitoring & Observability

### Health Checks

```bash
# API Health
curl http://localhost:8000/health

# Backend Health
curl http://localhost:3000/health
```

### Logs

```bash
# Docker Compose
docker-compose logs -f api
docker-compose logs -f backend

# Railway
railway logs  # Im jeweiligen Service-Ordner
```

### Performance Monitoring

- **Processing Time**: In jedem Extraction Log
- **Rate Limits**: Per API Key konfigurierbar
- **Error Rates**: In Statistics Endpoint

## 🛠️ Troubleshooting

### Problem: "Together AI API Error"

**Lösung:**
1. Überprüfe `TOGETHER_API_KEY` in API `.env`
2. Teste Key: https://docs.together.ai
3. Überprüfe Kontingent/Credits

### Problem: "MongoDB connection failed"

**Lösung:**
1. MongoDB Atlas Network Access prüfen (0.0.0.0/0 für Railway)
2. Connection String testen
3. User-Rechte in Atlas prüfen

### Problem: API kann Backend nicht erreichen

**Lösung:**
1. `BACKEND_URL` in API Service prüfen
2. `INTERNAL_SECRET` muss in BEIDEN Services identisch sein
3. Backend Health Check testen

### Problem: "Rate limit exceeded"

**Lösung:**
```bash
# Erhöhe Limits in Backend
railway variables set RATE_LIMIT_MAX_REQUESTS="500"
```

## 🤝 Contributing

Contributions sind willkommen! Bitte:

1. Fork das Repository
2. Feature Branch erstellen (`git checkout -b feature/AmazingFeature`)
3. Commit (`git commit -m 'Add AmazingFeature'`)
4. Push (`git push origin feature/AmazingFeature`)
5. Pull Request öffnen

## 📝 License

MIT License - siehe [LICENSE](LICENSE) Datei

## 👨‍💻 Autor

**ZurdOCR Team**

- GitHub: [@yourusername](https://github.com/yourusername)

## 🙏 Acknowledgments

- [Together AI](https://together.ai) - Vision Models
- [FastAPI](https://fastapi.tiangolo.com/) - Python Web Framework
- [Express.js](https://expressjs.com/) - Node.js Framework
- [MongoDB Atlas](https://www.mongodb.com/cloud/atlas) - Database
- [Railway](https://railway.app) - Hosting Platform

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/ZurdOCR/issues)
- **Dokumentation**: Siehe `RAILWAY_DEPLOYMENT.md` in API/Backend Ordnern
- **API Docs**: http://localhost:8000/docs (FastAPI Swagger UI)

---

**⭐ Wenn dir dieses Projekt gefällt, gib ihm einen Star auf GitHub!**
