//! CodeGuardian Performance Engine
//!
//! High-performance scanning module written in Rust.
//! Handles:
//! - Fast regex-based pattern matching
//! - Parallel file scanning with rayon
//! - Memory-efficient large file processing
//! - Native FFI for Python and Node.js bindings

pub mod scanner;
pub mod patterns;
pub mod ffi;

use std::path::Path;

/// Result type alias for CodeGuardian operations.
pub type Result<T> = std::result::Result<T, Error>;

/// Error type for CodeGuardian engine.
#[derive(Debug, thiserror::Error)]
pub enum Error {
    #[error("I/O error: {0}")]
    Io(#[from] std::io::Error),

    #[error("Pattern error: {0}")]
    Pattern(String),

    #[error("Parse error in {file}:{line}: {message}")]
    ParseError {
        file: String,
        line: usize,
        message: String,
    },
}

/// Language supported by CodeGuardian.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum Language {
    Python,
    TypeScript,
    JavaScript,
    Go,
    Rust,
    Java,
    Ruby,
    Php,
    C,
    Cpp,
    CSharp,
    Unknown,
}

impl Language {
    /// Detect language from file extension.
    pub fn from_extension(ext: &str) -> Self {
        match ext.to_lowercase().as_str() {
            ".py" | ".pyx" | ".pyi" => Language::Python,
            ".ts" | ".tsx" => Language::TypeScript,
            ".js" | ".jsx" | ".mjs" => Language::JavaScript,
            ".go" => Language::Go,
            ".rs" => Language::Rust,
            ".java" => Language::Java,
            ".rb" => Language::Ruby,
            ".php" => Language::Php,
            ".c" => Language::C,
            ".cpp" | ".cc" | ".cxx" | ".hpp" => Language::Cpp,
            ".cs" => Language::CSharp,
            _ => Language::Unknown,
        }
    }
}

/// A match found during scanning.
#[derive(Debug, Clone)]
pub struct Match {
    pub rule_id: String,
    pub file_path: String,
    pub line_number: usize,
    pub column: usize,
    pub matched_text: String,
    pub context: Vec<String>,
    pub severity: Severity,
}

/// Severity of a detected issue.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Severity {
    Critical,
    High,
    Medium,
    Low,
    Info,
}

/// Scan a single file against compiled patterns.
pub fn scan_file(file_path: &Path, content: &str, language: Language) -> Vec<Match> {
    let scanner = scanner::Scanner::new();
    scanner.scan_content(file_path, content, language)
}

/// Scan multiple files in parallel.
pub fn scan_files_parallel(file_paths: &[String]) -> Vec<Match> {
    scanner::scan_parallel(file_paths)
}
