# n8n-nodes-zurdocr

This is an n8n community node that integrates ZurdOCR into your n8n workflows. ZurdOCR provides powerful OCR (Optical Character Recognition), text parsing, and structured data extraction capabilities.

## Features

### 🔍 OCR Processing
- Extract text from images using advanced OCR technology
- Support for multiple languages (German, English, French, Spanish, Italian)
- Auto language detection
- GPU acceleration support
- Configurable confidence thresholds
- Support for both binary data and URL inputs

### 📝 Text Parsing
- Parse OCR results into structured sections
- Automatic section detection with hierarchy
- Confidence scoring for each section
- Deduplication of sections
- Configurable minimum confidence levels

### 📊 Structured Data Extraction
- Extract structured data from parsed sections
- Pre-built schemas for common document types:
  - Invoices
  - Receipts
  - Contracts
- Custom schema support
- Auto-detection of document types

## Installation

### Community Nodes (Recommended)

1. Go to **Settings > Community Nodes**
2. Select **Install**
3. Enter `n8n-nodes-zurdocr` in **Enter npm package name**
4. Click **Install**
5. Agree to the risks and confirm installation

### Manual Installation

Navigate to your n8n installation folder and run:

```bash
cd ~/.n8n
npm install n8n-nodes-zurdocr
```

For Docker-based installations, add this to your Dockerfile:

```dockerfile
RUN cd /usr/local/lib/node_modules/n8n && npm install n8n-nodes-zurdocr
```

## Prerequisites

You need a running instance of ZurdOCR API. You can:

1. Run it locally using the provided backend
2. Deploy it to a server
3. Use Docker:

```bash
cd backend
docker-compose up -d
```

## Configuration

### Credentials Setup

1. Add **ZurdOCR API** credentials in n8n
2. Enter your **API Key** (found in your ZurdOCR backend configuration)
3. Enter the **Base URL** of your ZurdOCR instance (default: `http://localhost:8000`)

### Test Connection

The credential configuration includes automatic testing. Click **Test** to verify your connection.

## Usage Examples

### Example 1: Simple OCR Processing

```
[HTTP Request Node] → [ZurdOCR Node] → [Process Results]
```

1. **HTTP Request**: Download an image
2. **ZurdOCR**:
   - Resource: OCR
   - Operation: Process Image
   - Input Type: Binary Data
   - Language: Auto Detect
3. **Process Results**: Use the extracted text

### Example 2: Complete Document Processing Pipeline

```
[Trigger] → [ZurdOCR OCR] → [ZurdOCR Text Parser] → [ZurdOCR Structured Data] → [Database]
```

1. **Trigger**: Receive a document (webhook, file upload, etc.)
2. **ZurdOCR OCR**:
   - Resource: OCR
   - Operation: Process Image
   - Input Type: Binary Data
3. **ZurdOCR Text Parser**:
   - Resource: Text Parsing
   - Operation: Parse Text
   - OCR Result: `{{ $json }}`
4. **ZurdOCR Structured Data**:
   - Resource: Structured Data
   - Operation: Extract
   - Parsed Sections: `{{ $json.sections }}`
   - Schema Type: Invoice
5. **Database**: Store the extracted structured data

### Example 3: Batch Processing with URL

```
[Spreadsheet] → [ZurdOCR Node] → [Save Results]
```

1. **Spreadsheet**: Contains image URLs
2. **ZurdOCR**:
   - Resource: OCR
   - Operation: Process Image
   - Input Type: URL
   - Image URL: `{{ $json.image_url }}`
3. **Save Results**: Export processed data

## Node Parameters

### OCR Resource

| Parameter | Type | Description |
|-----------|------|-------------|
| Input Type | Options | Binary Data or URL |
| Binary Property | String | Name of binary property (default: 'data') |
| Image URL | String | URL of image to process |
| Language | Options | Language of text (auto, de, en, fr, es, it) |
| Use GPU | Boolean | Enable GPU acceleration |
| Confidence Threshold | Number | Minimum confidence (0-1) |

### Text Parsing Resource

| Parameter | Type | Description |
|-----------|------|-------------|
| OCR Result | JSON | OCR result from previous node |
| Min Confidence | Number | Minimum section confidence (0-1) |

### Structured Data Resource

| Parameter | Type | Description |
|-----------|------|-------------|
| Parsed Sections | JSON | Parsed sections from previous node |
| Schema Type | Options | auto, invoice, receipt, contract, custom |
| Custom Schema | JSON | Custom extraction schema |

## API Endpoints Used

This node interacts with the following ZurdOCR API endpoints:

- `POST /ocr/process` - Process images with OCR
- `POST /text/parse` - Parse OCR text into sections
- `POST /data/extract` - Extract structured data

## Error Handling

The node includes comprehensive error handling:

- Invalid credentials
- Network errors
- API errors
- Invalid input data
- Failed OCR processing

Enable **Continue On Fail** in the node settings to handle errors gracefully in your workflow.

## Development

### Building the Node

```bash
npm install
npm run build
```

### Development Mode

```bash
npm run dev
```

### Linting

```bash
npm run lint
npm run lintfix
```

## Support

- **Documentation**: [ZurdOCR Documentation](https://github.com/your-repo/zurdocr)
- **Issues**: [GitHub Issues](https://github.com/your-repo/zurdocr/issues)
- **n8n Community**: [n8n Community Forum](https://community.n8n.io)

## License

MIT

## Version History

### 1.0.0
- Initial release
- OCR processing with multiple language support
- Text parsing with section detection
- Structured data extraction
- Support for binary data and URL inputs
- GPU acceleration support
- Custom schema support

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Credits

Built with ❤️ for the n8n community
