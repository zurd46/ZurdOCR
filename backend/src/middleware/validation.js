/**
 * Request validation middleware
 */
const Joi = require('joi');

/**
 * Validate extraction log data
 */
const validateExtractionLog = (req, res, next) => {
  const schema = Joi.object({
    extractionId: Joi.string().required(),
    extractedContent: Joi.string().allow('').required(),
    fileName: Joi.string().required(),
    originalFileName: Joi.string().required(),
    fileSize: Joi.number().integer().min(0).required(),
    mimeType: Joi.string().required(),
    pageCount: Joi.number().integer().min(0).allow(null),
    extractionType: Joi.string().valid('full', 'selective').required(),
    apiKey: Joi.string().required(),
    ipAddress: Joi.string().required(),
    status: Joi.string().valid('success', 'failed', 'partial').required(),
    errorMessage: Joi.string().allow(null),
    processingTime: Joi.number().min(0).required(),
    userAgent: Joi.string().allow(null),
    timestamp: Joi.date().iso(),
  });

  const { error } = schema.validate(req.body);

  if (error) {
    return res.status(400).json({
      success: false,
      error: 'Validation error',
      details: error.details.map(d => d.message),
    });
  }

  next();
};

/**
 * Validate API key creation
 */
const validateApiKeyCreation = (req, res, next) => {
  const schema = Joi.object({
    name: Joi.string().min(3).max(100).required(),
    description: Joi.string().max(500).allow(''),
    rateLimit: Joi.object({
      maxRequests: Joi.number().integer().min(1).max(10000),
      windowMs: Joi.number().integer().min(60000), // Min 1 minute
    }),
  });

  const { error } = schema.validate(req.body);

  if (error) {
    return res.status(400).json({
      success: false,
      error: 'Validation error',
      details: error.details.map(d => d.message),
    });
  }

  next();
};

/**
 * Validate pagination parameters
 */
const validatePagination = (req, res, next) => {
  const schema = Joi.object({
    page: Joi.number().integer().min(1).default(1),
    limit: Joi.number().integer().min(1).max(100).default(20),
  });

  const { error, value } = schema.validate(req.query);

  if (error) {
    return res.status(400).json({
      success: false,
      error: 'Invalid pagination parameters',
    });
  }

  req.pagination = value;
  next();
};

module.exports = {
  validateExtractionLog,
  validateApiKeyCreation,
  validatePagination,
};
