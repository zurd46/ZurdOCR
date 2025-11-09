/**
 * Admin routes - for API key management and statistics
 */
const express = require('express');
const ApiKey = require('../models/ApiKey');
const Extraction = require('../models/Extraction');
const { verifyAdminKey } = require('../middleware/auth');
const { validateApiKeyCreation, validatePagination } = require('../middleware/validation');
const { generateApiKey, hashApiKey } = require('../utils/crypto');

const router = express.Router();

/**
 * POST /api/admin/keys
 * Create a new API key
 */
router.post('/keys', verifyAdminKey, validateApiKeyCreation, async (req, res) => {
  try {
    const { name, description, rateLimit } = req.body;

    // Generate new API key
    const apiKey = generateApiKey();
    const hashedKey = hashApiKey(apiKey);

    // Create key document
    const keyDoc = new ApiKey({
      key: apiKey.substring(0, 8) + '...', // Store only prefix for reference
      hashedKey,
      name,
      description: description || '',
      rateLimit: rateLimit || {
        maxRequests: 100,
        windowMs: 900000,
      },
    });

    await keyDoc.save();

    // Return the full API key (only shown once!)
    res.status(201).json({
      success: true,
      message: 'API key created successfully',
      data: {
        id: keyDoc._id,
        apiKey, // Full key - shown only once!
        name: keyDoc.name,
        description: keyDoc.description,
        rateLimit: keyDoc.rateLimit,
        createdAt: keyDoc.createdAt,
      },
      warning: 'Save this API key securely. It will not be shown again!',
    });
  } catch (error) {
    console.error('Error creating API key:', error);
    res.status(500).json({
      success: false,
      error: 'Error creating API key',
    });
  }
});

/**
 * GET /api/admin/keys
 * List all API keys
 */
router.get('/keys', verifyAdminKey, validatePagination, async (req, res) => {
  try {
    const { page, limit } = req.pagination;
    const skip = (page - 1) * limit;

    const keys = await ApiKey.find()
      .select('-hashedKey -__v')
      .sort({ createdAt: -1 })
      .skip(skip)
      .limit(limit)
      .lean();

    const total = await ApiKey.countDocuments();

    res.json({
      success: true,
      data: keys,
      pagination: {
        page,
        limit,
        total,
        pages: Math.ceil(total / limit),
      },
    });
  } catch (error) {
    console.error('Error fetching API keys:', error);
    res.status(500).json({
      success: false,
      error: 'Error fetching API keys',
    });
  }
});

/**
 * DELETE /api/admin/keys/:id
 * Deactivate an API key
 */
router.delete('/keys/:id', verifyAdminKey, async (req, res) => {
  try {
    const { id } = req.params;

    const keyDoc = await ApiKey.findById(id);

    if (!keyDoc) {
      return res.status(404).json({
        success: false,
        error: 'API key not found',
      });
    }

    keyDoc.isActive = false;
    await keyDoc.save();

    res.json({
      success: true,
      message: 'API key deactivated successfully',
    });
  } catch (error) {
    console.error('Error deactivating API key:', error);
    res.status(500).json({
      success: false,
      error: 'Error deactivating API key',
    });
  }
});

/**
 * GET /api/admin/stats
 * Get system statistics
 */
router.get('/stats', verifyAdminKey, async (req, res) => {
  try {
    // Total extractions
    const totalExtractions = await Extraction.countDocuments();

    // Extractions by status
    const statusCounts = await Extraction.aggregate([
      {
        $group: {
          _id: '$status',
          count: { $sum: 1 },
        },
      },
    ]);

    // Last 7 days extractions
    const sevenDaysAgo = new Date();
    sevenDaysAgo.setDate(sevenDaysAgo.getDate() - 7);

    const last7Days = await Extraction.countDocuments({
      timestamp: { $gte: sevenDaysAgo },
    });

    // Active API keys
    const activeKeys = await ApiKey.countDocuments({ isActive: true });
    const totalKeys = await ApiKey.countDocuments();

    // Average processing time
    const avgProcessingTime = await Extraction.aggregate([
      {
        $group: {
          _id: null,
          avgTime: { $avg: '$processingTime' },
        },
      },
    ]);

    // Top 5 most used API keys
    const topKeys = await Extraction.aggregate([
      {
        $group: {
          _id: '$apiKeyUsed',
          count: { $sum: 1 },
        },
      },
      { $sort: { count: -1 } },
      { $limit: 5 },
    ]);

    res.json({
      success: true,
      data: {
        extractions: {
          total: totalExtractions,
          last7Days,
          byStatus: statusCounts.reduce((acc, { _id, count }) => {
            acc[_id] = count;
            return acc;
          }, {}),
        },
        apiKeys: {
          active: activeKeys,
          total: totalKeys,
          inactive: totalKeys - activeKeys,
        },
        performance: {
          avgProcessingTimeMs: avgProcessingTime[0]?.avgTime || 0,
        },
        topApiKeys: topKeys.map(k => ({
          hashedKey: k._id.substring(0, 16) + '...',
          extractionCount: k.count,
        })),
      },
    });
  } catch (error) {
    console.error('Error fetching stats:', error);
    res.status(500).json({
      success: false,
      error: 'Error fetching statistics',
    });
  }
});

module.exports = router;
