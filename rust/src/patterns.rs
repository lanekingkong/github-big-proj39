//! Pattern definitions and compilation for the CodeGuardian scanner.

use regex::Regex;
use once_cell::sync::Lazy;

/// Compiled pattern with metadata.
pub struct RulePattern {
    pub id: &'static str,
    pub regex: Lazy<Regex>,
    pub name: &'static str,
    pub description: &'static str,
    pub severity: &'static str,
    pub category: &'static str,
}

/// AI anti-pattern: Narrative comment
pub static AI001_NARRATIVE_COMMENT: Lazy<Regex> = Lazy::new(|| {
    Regex::new(r"(?m)^\s*#\s*(This|Here|Now|First|Next|Then|Finally)\s+(function|method|class|we|I|the|it)\s+(will|is|does|creates|returns|takes|sets|gets)").unwrap()
});

/// Security: Hardcoded secret
pub static SEC001_HARDCODED_SECRET: Lazy<Regex> = Lazy::new(|| {
    Regex::new(r"(?i)(api[_-]?key|api[_-]?secret|access[_-]?token|auth[_-]?token|password|passwd|secret)\s*[:=]\s*['""][^'""]{8,}['""]").unwrap()
});

/// Security: SQL injection risk
pub static SEC002_SQL_INJECTION: Lazy<Regex> = Lazy::new(|| {
    Regex::new(r"(?i)(execute|cursor\.execute|rawQuery)\s*\(\s*(f['""]|['""].*\%|['""].*\+)").unwrap()
});

/// Security: GitHub Token
pub static SEC_GITHUB_TOKEN: Lazy<Regex> = Lazy::new(|| {
    Regex::new(r"(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9_]{36,}").unwrap()
});

/// Performance: N+1 query pattern
pub static PERF001_N_PLUS_ONE: Lazy<Regex> = Lazy::new(|| {
    Regex::new(r"(?i)\.(filter|get|all|find|query|execute|fetch)\s*\(").unwrap()
});

/// All patterns with metadata.
pub static ALL_PATTERNS: Lazy<Vec<RulePattern>> = Lazy::new(|| {
    vec![
        RulePattern {
            id: "AI001",
            regex: AI001_NARRATIVE_COMMENT.clone(),
            name: "narrative-comment",
            description: "AI-generated narrative comment describing obvious behavior",
            severity: "low",
            category: "ai_anti_pattern",
        },
        RulePattern {
            id: "SEC001",
            regex: SEC001_HARDCODED_SECRET.clone(),
            name: "hardcoded-secret",
            description: "Hardcoded API key, token, or password",
            severity: "critical",
            category: "security",
        },
        RulePattern {
            id: "SEC002",
            regex: SEC002_SQL_INJECTION.clone(),
            name: "sql-injection-risk",
            description: "Potential SQL injection via string concatenation",
            severity: "critical",
            category: "security",
        },
        RulePattern {
            id: "SEC-GH",
            regex: SEC_GITHUB_TOKEN.clone(),
            name: "github-token-exposed",
            description: "GitHub personal access token in source code",
            severity: "critical",
            category: "security",
        },
        RulePattern {
            id: "PERF001",
            regex: PERF001_N_PLUS_ONE.clone(),
            name: "potential-n-plus-one",
            description: "Database/API query pattern that may cause N+1 queries",
            severity: "high",
            category: "performance",
        },
    ]
});
