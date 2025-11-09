/**
 * Internal routes - for API-to-Backend communication
 */
const express = require('express');
const Extraction = require('../models/Extraction');
const { verifyInternalSecret } = require('../middleware/auth');
const { validateExtractionLog } = require('../middleware/validation');
const { hashApiKey, hashIpAddress } = require('../utils/crypto');

const router = express.Router();

/**
 * POST /api/internal/log-extraction
 * Log extraction from FastAPI service
 */
router.post(
  '/log-extraction',
  verifyInternalSecret,
  validateExtractionLog,
  async (req, res) => {
    try {
      const {
        extractionId,
        extractedContent,
        fileName,
        originalFileName,
        fileSize,
        mimeType,
        pageCount,
        extractionType,
        apiKey,
        ipAddress,
        status,
        errorMessage,
        processingTime,
        userAgent,
        timestamp,
      } = req.body;

      // Hash sensitive data
      const hashedApiKey = hashApiKey(apiKey);
      const hashedIp = hashIpAddress(ipAddress);

      // Create extraction log
      const extraction = new Extraction({
        extractionId,
        timestamp: timestamp ? new Date(timestamp) : new Date(),
        extractedContent,
        fileName,
        originalFileName,
        fileSize,
        mimeType,
        pageCount,
        extractionType,
        apiKeyUsed: hashedApiKey,
        ipAddress: hashedIp,
        status,
        errorMessage,
        processingTime,
        metadata: {
          userAgent,
        },
      });

      await extraction.save();

      res.status(201).json({
        success: true,
        message: 'Extraction logged successfully',
        extractionId,
      });
    } catch (error) {
      console.error('Error logging extraction:', error);
      res.status(500).json({
        success: false,
        error: 'Error logging extraction',
      });
    }
  }
);

module.exports = router;
