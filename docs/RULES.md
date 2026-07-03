# CodeGuardian 规则系统

## 规则分类

### AI反模式 (AI001-AI008)

| ID | 名称 | 严重性 | 说明 |
|----|------|--------|------|
| AI001 | narrative-comment | LOW | AI生成的叙述性注释（如"This function will..."） |
| AI002 | swallowed-exception | HIGH | 裸except块后跟pass（吞并异常） |
| AI003 | unsafe-type-cast | MEDIUM | 无验证的类型断言（如`as Type`） |
| AI004 | duplicate-helper | MEDIUM | 重复实现的工具函数 |
| AI005 | todo-stub | LOW | 无上下文的TODO标记 |
| AI006 | verbose-name | LOW | 过长的变量名（>30字符） |
| AI007 | redundant-boilerplate | LOW | 不必要的样板代码 |
| AI008 | copy-paste-indicator | MEDIUM | 复制粘贴痕迹（相似度>90%的代码块） |

### 安全性 (SEC001-SEC005 + ENTROPY)

| ID | 名称 | 严重性 | CWE |
|----|------|--------|-----|
| SEC001 | hardcoded-secret | CRITICAL | CWE-798 |
| SEC002 | sql-injection | CRITICAL | CWE-89 |
| SEC003 | xss-vulnerability | CRITICAL | CWE-79 |
| SEC004 | command-injection | CRITICAL | CWE-78 |
| SEC005 | code-execution | CRITICAL | CWE-95 |
| SEC-ENTROPY | high-entropy-string | HIGH | — |

### 代码质量 (Q001-Q005)

| ID | 名称 | 严重性 | 说明 |
|----|------|--------|------|
| Q001 | function-too-long | MEDIUM | 函数超过100行 |
| Q002 | deep-nesting | MEDIUM | 嵌套深度超过4层 |
| Q003 | complex-condition | LOW | 条件表达式超过3个逻辑运算符 |
| Q004 | duplicate-code | MEDIUM | 重复代码块（相似度>95%） |
| Q005 | missing-docstring | LOW | 公共函数缺少文档字符串 |

### 性能 (PERF001-PERF004)

| ID | 名称 | 严重性 | 说明 |
|----|------|--------|------|
| PERF001 | n-plus-one-query | HIGH | 循环内数据库/API查询 |
| PERF002 | allocation-in-loop | MEDIUM | 循环内对象分配 |
| PERF003 | blocking-in-async | HIGH | 异步函数内阻塞调用 |
| PERF004 | inefficient-collection | LOW | 对列表使用线性搜索 |

## 自定义规则

在 `.codeguardian.yml` 中添加：

```yaml
rules:
  custom:
    - id: CUSTOM001
      name: my-custom-rule
      description: Detect my team's specific anti-pattern
      pattern: "specific_bad_pattern"
      severity: medium
      languages: [python]
      suggestion: "Use the approved alternative pattern"
```

## 规则开发指南

1. 每个规则必须有明确的检测目标和修复建议
2. 规则ID格式：`CATEGORY-NUMBER`（如 AI001, SEC002）
3. 提供至少3个正例和3个反例
4. 规则必须通过100个以上真实代码库的误报测试
