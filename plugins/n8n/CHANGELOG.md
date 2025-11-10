# Changelog

All notable changes to the ZurdOCR n8n node will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-01-10

### Added
- Initial release of ZurdOCR n8n node
- OCR Resource with image processing capabilities
  - Support for binary data input
  - Support for URL input
  - Multi-language support (German, English, French, Spanish, Italian)
  - Auto language detection
  - GPU acceleration option
  - Configurable confidence threshold
- Text Parsing Resource
  - Section detection with hierarchy
  - Confidence scoring
  - Section deduplication
  - Configurable minimum confidence
- Structured Data Extraction Resource
  - Auto-detection of document types
  - Pre-built schemas for invoices, receipts, and contracts
  - Custom schema support
  - Dynamic document type selection
- Comprehensive error handling
- Full TypeScript support
- Complete documentation and examples
- Example workflows for common use cases
- Docker support
- n8n Community Node compatibility

### Security
- API key authentication
- Secure credential storage
- Input validation

### Documentation
- Complete README with usage examples
- Detailed installation guide (INSTALLATION.md)
- Example workflows for various scenarios
- Troubleshooting guide
- Docker Compose examples

## [Unreleased]

### Planned Features
- Batch processing optimization
- Webhook support for async processing
- Custom output formatters
- Additional language support
- PDF direct processing
- Multi-page document support
- Quality assessment metrics
- Template management
- Advanced error recovery
- Performance metrics and logging
- Integration tests
- End-to-end workflow examples

### Under Consideration
- Support for handwriting recognition
- Table extraction capabilities
- Signature detection and verification
- Barcode/QR code reading
- Image preprocessing options
- Custom model training integration
- Caching layer for repeated requests
- Rate limiting configuration
- Webhook callbacks for long-running tasks
