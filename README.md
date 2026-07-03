# CodeGuardian 🛡️

> The all-in-one AI-powered code quality guardian & skills orchestration platform.
> 全方位AI代码质量守护与技能编排平台。

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://python.org)
[![Node](https://img.shields.io/badge/node-18%2B-green)](https://nodejs.org)
[![Rust](https://img.shields.io/badge/rust-1.75%2B-orange)](https://rust-lang.org)

**CodeGuardian** is the definitive code quality infrastructure for the AI-assisted development era. It combines a deterministic rule engine, LLM-powered review agents, AI anti-pattern detection, and a composable skills orchestration framework — ensuring every line of code, whether written by humans or AI, meets production-grade standards.

---

## 🎯 5W1H Framework

### WHAT — CodeGuardian是什么？

CodeGuardian是一个全方位的AI代码质量守护与技能编排平台。它融合了四大开源项目的核心优势：

| 灵感来源 | Stars | 借鉴内容 |
|---------|-------|---------|
| [Superpowers](https://github.com/obra/superpowers) | 224K | 技能框架 & 子代理驱动开发方法论 |
| [Open Code Review](https://github.com/alibaba/open-code-review) | - | 确定性工程+Agent混合架构 |
| [AISlop](https://github.com/scanaislop/aislop) | 300+ | AI代码反模式检测 |
| [agent-skills](https://github.com/addyosmani/agent-skills) | 61K | 生产级工程技能生态 |

### WHY — 为什么要创建CodeGuardian？

**核心痛点（数据支撑）**：
- **66%** 的开发者将"AI生成的代码几乎正确但不完全正确"列为日常最大痛点 *(Stack Overflow Developer Survey 2025)*
- **57%** 的工程团队将"AI集成到开发流程"视为#1挑战 *(Reveal 2026 Survey)*
- **45%** 的开发者认为调试AI生成代码比手写更耗时
- 开发者对AI工具的信任度已降至 **29-33%**，尽管84%在使用

**市场趋势**：
- AI Agent Skills生态是2026年6月GitHub增长最快赛道（单周+52K星）
- 代码质量门禁需求爆发式增长
- 企业级AI代码审查工具缺口巨大

### WHO — 谁需要CodeGuardion？

| 用户群体 | 使用场景 |
|---------|---------|
| **企业研发团队** | CI/CD集成，自动代码审查，质量门禁 |
| **个人开发者** | AI辅助编码后的质量检查，反模式扫描 |
| **开源项目维护者** | PR自动审查，贡献质量保障 |
| **技术管理者** | 团队代码质量度量，AI代码占比监控 |
| **安全工程师** | 安全漏洞扫描，合规检查 |

### WHEN — 何时使用？

- **Pre-commit**: 提交前的本地扫描
- **CI/CD Pipeline**: 自动PR审查
- **Post-AI-generation**: AI生成代码后的即时质量检查
- **Code Review**: 辅助人工审查
- **Onboarding**: 新成员代码规范培训

### WHERE — 部署在哪里？

- 本地开发环境（CLI + IDE插件）
- CI/CD流水线（GitHub Actions / GitLab CI / Jenkins）
- 云端SaaS（可选）
- 自托管服务器

### HOW — 如何实现？

**架构三原则**：
1. **确定性优先**：规则引擎确保结果可复现、稳定
2. **Agent增强**：LLM Agent处理需要上下文理解的复杂问题
3. **技能可编排**：Composable Skills实现灵活的能力组合

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        CodeGuardian CLI                          │
│                    (TypeScript / Node.js)                        │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │ Skills Engine│  │  Rule Engine │  │   Review Agents      │  │
│  │ (Orchestrator)│  │ (Deterministic)│  │   (LLM-Powered)    │  │
│  └──────┬───────┘  └──────┬───────┘  └──────────┬───────────┘  │
│         │                 │                      │               │
│  ┌──────┴─────────────────┴──────────────────────┴───────────┐  │
│  │                   Core Engine (Python)                     │  │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐ │  │
│  │  │ AST      │ │ Pattern  │ │ Security │ │ Performance  │ │  │
│  │  │ Analyzer │ │ Matcher  │ │ Scanner  │ │ Profiler     │ │  │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────────┘ │  │
│  └───────────────────────────────────────────────────────────┘  │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              Performance Module (Rust)                    │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │   │
│  │  │ Fast Scanner │  │ Parallel     │  │ Memory       │   │   │
│  │  │ (regex/AST)  │  │ Executor     │  │ Pool         │   │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘   │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Installation

```bash
# NPM (recommended)
npm install -g codeguardian

# Or via pip for Python API
pip install codeguardian-core

# Or build from source
git clone https://github.com/lanekingkong/codeguardian.git
cd codeguardian
make install
```

### Basic Usage

```bash
# Scan a codebase for AI anti-patterns
cg scan ./src

# Run full quality audit
cg audit --lang python,typescript --severity high

# AI-powered code review
cg review --pr 42 --model claude

# CI/CD integration
cg ci-check --gate 80

# Skills management
cg skills list
cg skills install anti-pattern-detection
```

---

## 📊 Supported Languages

| Language | AST Analysis | AI Patterns | Security | Style |
|----------|:---:|:---:|:---:|:---:|
| Python | ✅ | ✅ | ✅ | ✅ |
| TypeScript/JavaScript | ✅ | ✅ | ✅ | ✅ |
| Go | ✅ | ✅ | ✅ | ✅ |
| Rust | ✅ | ✅ | ✅ | ✅ |
| Java | ✅ | ✅ | ✅ | ✅ |
| Ruby | ✅ | ✅ | ✅ | ✅ |
| PHP | ✅ | ✅ | ✅ | ✅ |
| C/C++ | ✅ | ✅ | ✅ | 🚧 |
| C# | ✅ | ✅ | ✅ | 🚧 |
| Kotlin | 🚧 | 🚧 | ✅ | 🚧 |

---

## 🎯 Quality Score

CodeGuardian generates a 0-100 quality score for your codebase:

```
Score  │ Grade │ Meaning
───────┼───────┼────────────────────────────
95-100 │ A+    │ Production-ready excellence
85-94  │ A     │ High quality, minor issues
75-84  │ B     │ Good, some improvements needed
60-74  │ C     │ Needs attention
40-59  │ D     │ Multiple concerns
0-39   │ F     │ Critical issues detected
```

---

## 📖 Documentation

- [Getting Started](docs/en/getting-started.md) | [快速入门](docs/zh/getting-started.md)
- [Architecture](docs/en/architecture.md) | [架构设计](docs/zh/architecture.md)
- [Skills Guide](docs/en/skills-guide.md) | [技能指南](docs/zh/skills-guide.md)
- [Rule Reference](docs/en/rules.md) | [规则参考](docs/zh/rules.md)
- [API Reference](docs/en/api.md) | [API文档](docs/zh/api.md)
- [Contributing](CONTRIBUTING.md) | [贡献指南](CONTRIBUTING.zh-CN.md)

---

## 🤝 Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

---

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

---

**Built with ❤️ by [lanekingkong](https://github.com/lanekingkong) and the open-source community.**
