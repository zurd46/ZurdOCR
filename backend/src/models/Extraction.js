/**
 * Extraction Log Model
 */
const mongoose = require('mongoose');

const extractionSchema = new mongoose.Schema({
  extractionId: {
    type: String,
    required: true,
    unique: true,
    index: true,
  },
  timestamp: {
    type: Date,
    required: true,
    default: Date.now,
    index: true,
  },
  extractedContent: {
    type: String,
    required: true,
  },
  fileName: {
    type: String,
    required: true,
  },
  originalFileName: {
    type: String,
    required: true,
  },
  fileSize: {
    type: Number,
    required: true,
  },
  mimeType: {
    type: String,
    required: true,
  },
  pageCount: {
    type: Number,
    default: null,
  },
  extractionType: {
    type: String,
    enum: ['full', 'selective'],
    required: true,
  },
  // Anonymized API key (hashed)
  apiKeyUsed: {
    type: String,
    required: true,
    index: true,
  },
  // Hashed IP address
  ipAddress: {
    type: String,
    required: true,
  },
  status: {
    type: String,
    enum: ['success', 'failed', 'partial'],
    required: true,
    index: true,
  },
  errorMessage: {
    type: String,
    default: null,
  },
  processingTime: {
    type: Number,
    required: true,
  },
  metadata: {
    userAgent: String,
    ocrConfidence: Number,
  },
}, {
  timestamps: true, // Adds createdAt and updatedAt
});

// Indexes for efficient queries
extractionSchema.index({ apiKeyUsed: 1, timestamp: -1 });
extractionSchema.index({ status: 1, timestamp: -1 });

// Virtual for summary (without full content)
extractionSchema.virtual('summary').get(function() {
  return {
    extractionId: this.extractionId,
    timestamp: this.timestamp,
    originalFileName: this.originalFileName,
    fileSize: this.fileSize,
    mimeType: this.mimeType,
    pageCount: this.pageCount,
    status: this.status,
    processingTime: this.processingTime,
  };
});

module.exports = mongoose.model('Extraction', extractionSchema);
