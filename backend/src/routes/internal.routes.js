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
 * POST /api/internal/validate-key
 * Validate API key and increment usage
 */
router.post('/validate-key', verifyInternalSecret, async (req, res) => {
  try {
    const { apiKey } = req.body;

    if (!apiKey) {
      return res.status(400).json({
        success: false,
        error: 'API key required',
      });
    }

    // Hash the provided key
    const hashedKey = hashApiKey(apiKey);

    // Find API key in database
    const ApiKey = require('../models/ApiKey');
    const keyDoc = await ApiKey.findOne({
      hashedKey,
      isActive: true
    });

    if (!keyDoc) {
      return res.status(401).json({
        success: false,
        error: 'Invalid or inactive API key',
      });
    }

    // Increment usage
    await keyDoc.incrementUsage();

    res.json({
      success: true,
      valid: true,
      keyInfo: {
        name: keyDoc.name,
        rateLimit: keyDoc.rateLimit,
      },
    });
  } catch (error) {
    console.error('Error validating API key:', error);
    res.status(500).json({
      success: false,
      error: 'Error validating API key',
    });
  }
});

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
