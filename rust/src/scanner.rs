use std::path::Path;
use rayon::prelude::*;
use crate::{Match, Language, Severity};

pub struct Scanner {
    patterns: Vec<CompiledPattern>,
}

struct CompiledPattern {
    rule_id: String,
    regex: regex::Regex,
    severity: Severity,
    category: String,
    languages: Vec<Language>,
}

impl Scanner {
    pub fn new() -> Self {
        Scanner {
            patterns: Self::builtin_patterns(),
        }
    }

    /// Scan a single file's content.
    pub fn scan_content(&self, file_path: &Path, content: &str, language: Language) -> Vec<Match> {
        let lines: Vec<&str> = content.lines().collect();
        let mut matches = Vec::new();

        for pattern in &self.patterns {
            // Skip patterns not applicable to this language
            if !pattern.languages.is_empty() && !pattern.languages.contains(&language) {
                continue;
            }

            for (line_num, line) in lines.iter().enumerate() {
                for cap in pattern.regex.find_iter(line) {
                    let context_start = line_num.saturating_sub(2);
                    let context_end = (line_num + 3).min(lines.len());
                    let context: Vec<String> = lines[context_start..context_end]
                        .iter()
                        .map(|s| s.to_string())
                        .collect();

                    matches.push(Match {
                        rule_id: pattern.rule_id.clone(),
                        file_path: file_path.to_string_lossy().to_string(),
                        line_number: line_num + 1,
                        column: cap.start() + 1,
                        matched_text: cap.as_str().to_string(),
                        context,
                        severity: pattern.severity,
                    });
                }
            }
        }

        matches
    }

    /// Register all built-in detection patterns.
    fn builtin_patterns() -> Vec<CompiledPattern> {
        vec![
            // ── AI Anti-Patterns ─────────────────────────────
            CompiledPattern {
                rule_id: "AI001".into(),
                regex: regex::Regex::new(
                    r"(?mi)^\s*#\s*(This|Here|Now|First|Next|Then|Finally)\s+(function|method|class|we|I|the|it)\s+(will|is|does|creates|returns|takes|sets|gets)"
                ).unwrap(),
                severity: Severity::Low,
                category: "ai_anti_pattern".into(),
                languages: vec![Language::Python],
            },
            CompiledPattern {
                rule_id: "AI002".into(),
                regex: regex::Regex::new(
                    r"(?m)^\s*except\s*(Exception)?\s*:\s*\n\s*pass"
                ).unwrap(),
                severity: Severity::High,
                category: "ai_anti_pattern".into(),
                languages: vec![Language::Python],
            },
            CompiledPattern {
                rule_id: "AI003".into(),
                regex: regex::Regex::new(
                    r"\bas\s+\w+\b"
                ).unwrap(),
                severity: Severity::Medium,
                category: "ai_anti_pattern".into(),
                languages: vec![Language::TypeScript, Language::JavaScript],
            },
            CompiledPattern {
                rule_id: "AI005".into(),
                regex: regex::Regex::new(
                    r"(?m)^\s*#\s*TODO\s*$"
                ).unwrap(),
                severity: Severity::Low,
                category: "ai_anti_pattern".into(),
                languages: vec![Language::Python, Language::TypeScript, Language::JavaScript, Language::Go, Language::Rust, Language::Java, Language::Ruby, Language::Php],
            },

            // ── Security ─────────────────────────────────────
            CompiledPattern {
                rule_id: "SEC001".into(),
                regex: regex::Regex::new(
                    r"(?i)(api[_-]?key|api[_-]?secret|access[_-]?token|auth[_-]?token|password|passwd|secret)\s*[:=]\s*['""][^'""]{8,}['""]"
                ).unwrap(),
                severity: Severity::Critical,
                category: "security".into(),
                languages: vec![],
            },
            CompiledPattern {
                rule_id: "SEC003".into(),
                regex: regex::Regex::new(
                    r"(?i)(innerHTML|dangerouslySetInnerHTML|document\.write)\s*="
                ).unwrap(),
                severity: Severity::Critical,
                category: "security".into(),
                languages: vec![Language::TypeScript, Language::JavaScript],
            },
        ]
    }
}

/// Scan multiple files in parallel using rayon.
pub fn scan_parallel(file_paths: &[String]) -> Vec<Match> {
    let scanner = Scanner::new();

    file_paths
        .par_iter()
        .flat_map(|path_str| {
            let path = Path::new(path_str);
            let language = Language::from_extension(
                path.extension()
                    .and_then(|e| e.to_str())
                    .unwrap_or("")
            );

            match std::fs::read_to_string(path) {
                Ok(content) => scanner.scan_content(path, &content, language),
                Err(_) => Vec::new(),
            }
        })
        .collect()
}
