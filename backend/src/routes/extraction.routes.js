/**
 * Extraction routes - for retrieving extraction history
 */
const express = require('express');
const Extraction = require('../models/Extraction');
const { verifyApiKey } = require('../middleware/auth');
const { validatePagination } = require('../middleware/validation');

const router = express.Router();

/**
 * GET /api/extractions
 * Get list of extractions for the authenticated API key
 */
router.get('/', verifyApiKey, validatePagination, async (req, res) => {
  try {
    const { page, limit } = req.pagination;
    const skip = (page - 1) * limit;

    // Find extractions for this API key
    const extractions = await Extraction.find({
      apiKeyUsed: req.apiKey.hashedKey,
    })
      .select('-extractedContent -__v') // Exclude full content
      .sort({ timestamp: -1 })
      .skip(skip)
      .limit(limit)
      .lean();

    // Get total count
    const total = await Extraction.countDocuments({
      apiKeyUsed: req.apiKey.hashedKey,
    });

    res.json({
      success: true,
      data: extractions,
      pagination: {
        page,
        limit,
        total,
        pages: Math.ceil(total / limit),
      },
    });
  } catch (error) {
    console.error('Error fetching extractions:', error);
    res.status(500).json({
      success: false,
      error: 'Error fetching extractions',
    });
  }
});

/**
 * GET /api/extractions/:id
 * Get full extraction details including extracted text
 */
router.get('/:id', verifyApiKey, async (req, res) => {
  try {
    const { id } = req.params;

    const extraction = await Extraction.findOne({
      extractionId: id,
      apiKeyUsed: req.apiKey.hashedKey, // Only allow access to own extractions
    }).lean();

    if (!extraction) {
      return res.status(404).json({
        success: false,
        error: 'Extraction not found',
      });
    }

    res.json({
      success: true,
      data: extraction,
    });
  } catch (error) {
    console.error('Error fetching extraction:', error);
    res.status(500).json({
      success: false,
      error: 'Error fetching extraction',
    });
  }
});

module.exports = router;
