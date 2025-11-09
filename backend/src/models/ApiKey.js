/**
 * API Key Model
 */
const mongoose = require('mongoose');

const apiKeySchema = new mongoose.Schema({
  key: {
    type: String,
    required: true,
    unique: true,
  },
  hashedKey: {
    type: String,
    required: true,
    unique: true,
  },
  name: {
    type: String,
    required: true,
  },
  description: {
    type: String,
    default: '',
  },
  isActive: {
    type: Boolean,
    default: true,
    index: true,
  },
  createdBy: {
    type: String,
    default: 'admin',
  },
  lastUsed: {
    type: Date,
    default: null,
  },
  usageCount: {
    type: Number,
    default: 0,
  },
  rateLimit: {
    maxRequests: {
      type: Number,
      default: 100,
    },
    windowMs: {
      type: Number,
      default: 900000, // 15 minutes
    },
  },
}, {
  timestamps: true,
});

// Index for active keys
apiKeySchema.index({ isActive: 1, createdAt: -1 });

// Method to increment usage
apiKeySchema.methods.incrementUsage = async function() {
  this.usageCount += 1;
  this.lastUsed = new Date();
  await this.save();
};

module.exports = mongoose.model('ApiKey', apiKeySchema);
