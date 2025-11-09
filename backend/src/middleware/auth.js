/**
 * Authentication middleware
 */
const { hashApiKey } = require('../utils/crypto');
const ApiKey = require('../models/ApiKey');
const config = require('../config');

/**
 * Verify API key from X-API-Key header
 */
const verifyApiKey = async (req, res, next) => {
  try {
    const apiKey = req.headers['x-api-key'];

    if (!apiKey) {
      return res.status(401).json({
        success: false,
        error: 'API key required',
      });
    }

    // Hash the provided key
    const hashedKey = hashApiKey(apiKey);

    // Find API key in database
    const keyDoc = await ApiKey.findOne({ hashedKey, isActive: true });

    if (!keyDoc) {
      return res.status(401).json({
        success: false,
        error: 'Invalid or inactive API key',
      });
    }

    // Update usage
    await keyDoc.incrementUsage();

    // Attach key info to request
    req.apiKey = {
      id: keyDoc._id,
      hashedKey: keyDoc.hashedKey,
      name: keyDoc.name,
    };

    next();
  } catch (error) {
    console.error('API key verification error:', error);
    return res.status(500).json({
      success: false,
      error: 'Authentication error',
    });
  }
};

/**
 * Verify admin secret from X-Admin-Key header
 */
const verifyAdminKey = (req, res, next) => {
  try {
    const adminKey = req.headers['x-admin-key'];

    if (!adminKey || adminKey !== config.secrets.admin) {
      return res.status(403).json({
        success: false,
        error: 'Admin access denied',
      });
    }

    next();
  } catch (error) {
    console.error('Admin key verification error:', error);
    return res.status(500).json({
      success: false,
      error: 'Authentication error',
    });
  }
};

/**
 * Verify internal secret for API-to-Backend communication
 */
const verifyInternalSecret = (req, res, next) => {
  try {
    const internalSecret = req.headers['x-internal-secret'];

    if (!internalSecret || internalSecret !== config.secrets.internal) {
      return res.status(403).json({
        success: false,
        error: 'Internal access denied',
      });
    }

    next();
  } catch (error) {
    console.error('Internal secret verification error:', error);
    return res.status(500).json({
      success: false,
      error: 'Authentication error',
    });
  }
};

module.exports = {
  verifyApiKey,
  verifyAdminKey,
  verifyInternalSecret,
};
