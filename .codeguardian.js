// CodeGuardian default configuration
module.exports = {
  configVersion: '1.0',
  
  // Quality gates for different workflows
  gates: {
    pre_commit: 80,    // Prevent commit if score < 80
    pr_merge: 85,      // Block PR merge if score < 85
    release: 90,       // Block release if score < 90
  },

  // Languages to scan (empty = auto-detect all)
  languages: [],

  // Directories to exclude
  exclude: [
    'node_modules',
    '__pycache__',
    '.git',
    'venv',
    '.venv',
    'dist',
    'build',
    'target',
    '.next',
    '.nuxt',
    'coverage',
    '.nyc_output',
  ],

  // Maximum file size to scan (KB)
  maxFileSizeKb: 500,

  // Rules configuration
  rules: {
    // AI anti-patterns
    antiPatterns: {
      enabled: true,
      severity: 'low',
    },
    // Security scanning
    security: {
      enabled: true,
      severity: 'critical',
      entropyThreshold: 4.0,
    },
    // Performance profiling
    performance: {
      enabled: true,
      severity: 'high',
    },
    // Style checks
    style: {
      enabled: false,
      severity: 'low',
    },
  },

  // AI review settings
  aiReview: {
    enabled: false,
    model: 'claude-sonnet-4-20250514',
    maxTokens: 4096,
    reviewDepth: 'standard',
  },

  // Output format
  output: {
    format: 'text', // text, json, sarif
    color: true,
    showSuggestions: true,
  },

  // Parallel scanning
  parallel: {
    enabled: true,
    maxWorkers: 0, // 0 = auto (CPU count)
  },
};
