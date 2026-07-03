# CodeGuardian 安装指南

## 系统要求

- **Python**: 3.10+
- **Node.js**: 18+（仅CLI）
- **Rust**: 1.75+（仅从源码构建性能引擎）

## 快速安装

### 方式1：pip 安装（推荐）

```bash
pip install codeguardian-core
```

### 方式2：npm 全局安装

```bash
npm install -g codeguardian
```

### 方式3：从源码构建

```bash
git clone https://github.com/lanekingkong/codeguardian.git
cd codeguardian

# 一键安装
make install

# 或分步安装
pip install -e python/
npm install && npm run build
cd rust && cargo build --release
```

## 验证安装

```bash
cg --version
cg scan --help
```

## IDE 集成

### VS Code

安装 CodeGuardian VS Code 扩展（即将发布）：

```bash
code --install-extension lanekingkong.codeguardian
```

### JetBrains

CodeGuardian JetBrains 插件（即将发布）。

## 卸载

```bash
pip uninstall codeguardian-core
npm uninstall -g codeguardian
```
