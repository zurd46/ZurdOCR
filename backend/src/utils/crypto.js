/**
 * Cryptographic utilities for hashing
 */
const crypto = require('crypto');
const config = require('../config');

/**
 * Hash a string using SHA-256
 */
const hashString = (input) => {
  return crypto
    .createHash('sha256')
    .update(input + config.secrets.apiKey)
    .digest('hex');
};

/**
 * Hash an IP address
 */
const hashIpAddress = (ip) => {
  return hashString(ip);
};

/**
 * Hash an API key
 */
const hashApiKey = (apiKey) => {
  return hashString(apiKey);
};

/**
 * Generate a random API key
 */
const generateApiKey = () => {
  return crypto.randomBytes(32).toString('hex');
};

/**
 * Generate a secure random string
 */
const generateRandomString = (length = 32) => {
  return crypto.randomBytes(length).toString('hex');
};

module.exports = {
  hashString,
  hashIpAddress,
  hashApiKey,
  generateApiKey,
  generateRandomString,
};
