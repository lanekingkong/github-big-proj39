# CodeGuardian 技能开发指南

## 什么是技能？

技能是CodeGuardian的可扩展模块，每个技能是一个独立的Markdown文档，包含检测逻辑、使用说明和验证步骤。技能系统借鉴了cursor/superpowers的SKILL.md规范和agent-skills的工程技能生态。

## 技能结构

```
skills/
├── anti-pattern-detection/
│   └── SKILL.md
├── security-audit/
│   └── SKILL.md
├── code-review/
│   └── SKILL.md
└── your-custom-skill/
    └── SKILL.md
```

## SKILL.md 格式

```yaml
---
name: my-custom-skill
version: 1.0.0
description: Brief description of what this skill does
trigger: auto | manual | pre_commit | post_generation | on_review | ci_check
category: code-quality | security | performance | review | ci-cd | custom
languages: [python, typescript]  # Empty = all languages
tags: [custom, quality, team-standard]
---

# Skill Name

Detailed description of the skill.

## What It Detects

- Pattern A
- Pattern B

## Usage

```
cg skills run my-custom-skill --path ./src
```

## Configuration

```yaml
my_custom_skill:
  threshold: 0.8
```
```

## 技能触发方式

| 触发器 | 说明 |
|--------|------|
| `auto` | 每次扫描自动运行 |
| `manual` | 需手动执行 `cg skills run` |
| `pre_commit` | Git pre-commit钩子触发 |
| `post_generation` | AI代码生成后触发 |
| `on_review` | PR审查时触发 |
| `ci_check` | CI/CD流水线中触发 |

## 内置技能参考

1. **anti-pattern-detection** — 检测AI代码生成器常见反模式
2. **security-audit** — CWE映射的安全漏洞扫描
3. **performance-profiler** — 性能反模式静态检测
4. **code-review** — 混合代码审查（规则+AI）
5. **ci-quality-gate** — CI/CD质量门禁

## 发布技能

将技能目录提交到GitHub仓库，在 `skills/` 目录下创建PR。

社区技能市场（即将上线）：
```bash
cg skills search "python linting"
cg skills install community/python-linter
cg skills publish ./my-skill
```
