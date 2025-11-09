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
 * Deactivate an API key (soft delete)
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
 * DELETE /api/admin/keys/:id/permanent
 * Permanently delete an API key (hard delete)
 */
router.delete('/keys/:id/permanent', verifyAdminKey, async (req, res) => {
  try {
    const { id } = req.params;

    const keyDoc = await ApiKey.findById(id);

    if (!keyDoc) {
      return res.status(404).json({
        success: false,
        error: 'API key not found',
      });
    }

    // Only allow permanent deletion of inactive keys
    if (keyDoc.isActive) {
      return res.status(400).json({
        success: false,
        error: 'Cannot permanently delete active API key. Deactivate it first.',
      });
    }

    await ApiKey.findByIdAndDelete(id);

    res.json({
      success: true,
      message: 'API key permanently deleted',
    });
  } catch (error) {
    console.error('Error permanently deleting API key:', error);
    res.status(500).json({
      success: false,
      error: 'Error permanently deleting API key',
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

/**
 * POST /api/admin/connection-token
 * Generate a connection token for API-Backend communication
 */
router.post('/connection-token', verifyAdminKey, async (req, res) => {
  try {
    const { name, description, expiresInDays } = req.body;

    // Generate connection token
    const connectionToken = generateApiKey();
    const hashedToken = hashApiKey(connectionToken);

    // Calculate expiration date
    const expiresAt = expiresInDays
      ? new Date(Date.now() + expiresInDays * 24 * 60 * 60 * 1000)
      : null;

    // Create token document (using ApiKey model with special flag)
    const tokenDoc = new ApiKey({
      key: connectionToken.substring(0, 8) + '...', // Store only prefix
      hashedKey: hashedToken,
      name: name || 'Connection Token',
      description: description || 'Internal API-Backend connection token',
      isActive: true,
      rateLimit: {
        maxRequests: 10000, // Higher limit for internal use
        windowMs: 900000,
      },
    });

    await tokenDoc.save();

    res.status(201).json({
      success: true,
      message: 'Connection token created successfully',
      data: {
        id: tokenDoc._id,
        connectionToken, // Full token - shown only once!
        name: tokenDoc.name,
        description: tokenDoc.description,
        expiresAt,
        createdAt: tokenDoc.createdAt,
      },
      warning: 'Save this connection token securely. It will not be shown again!',
      usage: {
        header: 'X-Internal-Secret',
        value: connectionToken,
        example: `curl -H "X-Internal-Secret: ${connectionToken}" ...`,
      },
    });
  } catch (error) {
    console.error('Error creating connection token:', error);
    res.status(500).json({
      success: false,
      error: 'Error creating connection token',
    });
  }
});

/**
 * GET /api/admin/connection-tokens
 * List all connection tokens
 */
router.get('/connection-tokens', verifyAdminKey, async (req, res) => {
  try {
    // For now, we use the same ApiKey model
    // In production, you might want a separate ConnectionToken model
    const tokens = await ApiKey.find()
      .select('-hashedKey -__v')
      .sort({ createdAt: -1 })
      .lean();

    res.json({
      success: true,
      data: tokens.map(token => ({
        id: token._id,
        name: token.name,
        description: token.description,
        isActive: token.isActive,
        createdAt: token.createdAt,
        lastUsed: token.lastUsed,
        usageCount: token.usageCount,
      })),
    });
  } catch (error) {
    console.error('Error fetching connection tokens:', error);
    res.status(500).json({
      success: false,
      error: 'Error fetching connection tokens',
    });
  }
});

module.exports = router;
