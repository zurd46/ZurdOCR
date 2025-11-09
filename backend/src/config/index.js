/**
 * Configuration settings
 */
require('dotenv').config();

module.exports = {
  env: process.env.NODE_ENV || 'development',
  port: process.env.PORT || 3000,

  mongodb: {
    uri: process.env.MONGODB_URI,
  },

  secrets: {
    admin: process.env.ADMIN_SECRET,
    apiKey: process.env.API_KEY_SECRET,
    internal: process.env.INTERNAL_SECRET,
  },

  cors: {
    origins: process.env.ALLOWED_ORIGINS
      ? process.env.ALLOWED_ORIGINS.split(',')
      : ['http://localhost:8000'],
  },

  rateLimit: {
    windowMs: parseInt(process.env.RATE_LIMIT_WINDOW_MS) || 900000, // 15 minutes
    maxRequests: parseInt(process.env.RATE_LIMIT_MAX_REQUESTS) || 100,
  },

  logging: {
    level: process.env.LOG_LEVEL || 'info',
  },
};
