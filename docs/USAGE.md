# CodeGuardian 使用手册

## 命令概览

| 命令 | 说明 | 示例 |
|------|------|------|
| `cg scan [path]` | 确定性规则扫描 | `cg scan ./src -s medium` |
| `cg audit [path]` | 全面质量审计 | `cg audit . --gate 80` |
| `cg review <path>` | AI辅助代码审查 | `cg review ./src -m claude` |
| `cg ci-check` | CI/CD质量门禁 | `cg ci-check --gate 85 --sarif results.sarif` |
| `cg skills [action]` | 技能管理 | `cg skills list` |
| `cg --help` | 帮助信息 | `cg scan --help` |

## 扫描示例

### 基本扫描

```bash
# 扫描当前目录
cg scan .

# 扫描指定目录，输出JSON
cg scan ./src -f json -o results.json

# 只显示高危问题
cg scan . -s high

# 只扫描Python文件
cg scan . -l python
```

### 质量审计

```bash
# 全面审计，质量门分数80
cg audit . --gate 80

# 审计指定语言
cg audit ./src -l python,typescript
```

### AI审查

```bash
# 使用Claude进行AI审查
cg review ./src -m claude

# 审查单个文件
cg review ./src/api.py -m gpt-4o
```

### CI/CD集成

```bash
# 生成SARIF报告
cg ci-check --gate 85 --sarif codeguardian.sarif

# 严格模式（阻塞部署）
cg ci-check --gate 90
```

### 技能管理

```bash
# 列出所有技能
cg skills list

# 按类别筛选
cg skills list -c security

# 运行特定技能
cg skills run security-audit --path ./src

# 安装社区技能
cg skills install community/dependency-checker
```

## 输出格式

### Text（默认）

```
🛡️  CodeGuardian v1.0.0
Quality Score: 85.2/100 (B+)
Files: 42 | Lines: 12,483 | Issues: 7 | Duration: 1,234ms

┌──────────┬──────────┬──────────────────────┬──────────┬──────────┐
│ Severity │ Category │ Title                │ Location │ Fix      │
├──────────┼──────────┼──────────────────────┼──────────┼──────────┤
│ CRITICAL │ security │ hardcoded-api-key    │ api.py:5 │ Use .env │
│ HIGH     │ security │ sql-injection-risk   │ db.py:23 │ Use ORM  │
│ MEDIUM   │ quality  │ function-too-long    │ main.py:120│ Split   │
└──────────┴──────────┴──────────────────────┴──────────┴──────────┘
```

### JSON

```bash
cg scan . -f json -o results.json
```

```json
{
  "id": "scan-20260625T120000",
  "project_path": "/home/user/project",
  "quality_score": {"score": 85.2, "grade": "B+"},
  "files_scanned": 42,
  "total_lines": 12483,
  "issues": [...]
}
```

### SARIF（GitHub Code Scanning）

```bash
cg scan . -f sarif -o results.sarif
```

## 质量分数计算

```
质量分数 = 100 - SUM(每个问题的扣分)

扣分权重：
- CRITICAL: 10分
- HIGH: 5分
- MEDIUM: 2分
- LOW: 1分
- INFO: 0分

等级对应：
A  (90-100): 生产就绪
B+ (80-89):  良好
B  (70-79):  可接受
C+ (60-69):  需要改进
C  (50-59):  有风险
D  (0-49):   不推荐
```

## 忽略规则

在文件中添加注释：

```python
# cg:ignore AI001
def obvious_function():  # This function demonstrates...
    pass
```

在 `.codeguardian.yml` 中全局忽略：

```yaml
ignore:
  files:
    - "tests/**"
    - "**/generated/**"
  rules:
    - "AI001"
    - "LOW001"
```
