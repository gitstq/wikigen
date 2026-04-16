<div align="center">

<h1>📚 wikigen</h1>

<p>
  <a href="README.md">简体中文</a> ·
  <a href="README.zh-TW.md">繁體中文</a> ·
  <a href="README.en.md">English</a>
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue?style=flat-square&logo=python" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/Zero%20Dependencies-✓-brightgreen?style=flat-square" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=flat-square" alt="MIT License">
  <img src="https://img.shields.io/badge/Tests-24%2F24%20Passed-success?style=flat-square" alt="Tests">
  <img src="https://img.shields.io/badge/LLM%20Backends-OpenAI%20%7C%20Anthropic%20%7C%20Ollama-purple?style=flat-square" alt="LLM">
</p>

<p><strong>命令行优先的 LLM 知识提取 & Wiki 自动构建工具</strong></p>
<p>一条命令，将任意 URL / 文件 / 文本 转化为结构化、互联的 Markdown 知识库</p>

</div>

---

## 🎉 项目介绍

**wikigen** 是一个受 [Andrej Karpathy LLM Wiki 模式](https://github.com/nashsu/llm_wiki)启发，独立自研的**命令行知识提取与 Wiki 构建工具**。

### 解决的核心痛点

- 📰 看完文章/文档后没有沉淀，知识散落四处
- 🗂️ 手动整理笔记耗时费力，难以维护内链
- 🖥️ 现有工具（如 Obsidian、Notion）需要图形界面，无法在服务器/脚本中使用
- 🤖 传统 RAG 只会"查询"，不会"理解"和"结构化"知识

### 自研差异化亮点

| 对比维度 | llm_wiki (原项目) | **wikigen（本项目）** |
|---------|-----------------|-------------------|
| 运行方式 | Electron 桌面应用 | **纯 CLI，零 GUI 依赖** |
| 安装方式 | 下载安装包 | **pip install wikigen** |
| 运行环境 | 仅桌面 | **桌面 + 服务器 + CI/CD + 脚本** |
| 外部依赖 | Electron + 多依赖 | **零强制依赖（纯 Python 标准库）** |
| 内链生成 | 无 | **自动 `[[Obsidian 兼容]]` 内链** |
| 导出格式 | 单一 | **Markdown / JSON / HTML 三格式** |
| 管道支持 | 无 | **Unix 管道全支持** |
| LLM 后端 | 固定 | **OpenAI / Anthropic / Ollama 可切换** |

---

## ✨ 核心特性

- 🌐 **多源输入** — 支持 URL 抓取、本地文件读取、stdin 管道输入
- 🧠 **LLM 智能解析** — 自动提取标题、摘要、标签、核心概念、要点
- 🔗 **Obsidian 内链** — 自动将相关概念替换为 `[[内链]]` 格式，与 Obsidian 100% 兼容
- 🏷️ **标签体系** — 自动归类标签，生成标签索引页
- 💾 **本地 JSON 存储** — 零数据库依赖，数据完全本地可控
- 📦 **多格式导出** — 一键导出 Markdown 单文件、JSON 数据包、自包含 HTML
- ⚡ **零强制依赖** — 纯 Python 标准库，无需 `pip install` 任何第三方库
- 🔀 **多 LLM 后端** — 支持 OpenAI API / Anthropic Claude / Ollama 本地模型
- 📡 **Unix 管道友好** — 完整支持管道操作，可嵌入脚本和 CI/CD

---

## 🚀 快速开始

### 环境要求

- Python 3.8+
- 任意 LLM API Key：[OpenAI](https://platform.openai.com/api-keys) / [Anthropic](https://console.anthropic.com/) / [Ollama](https://ollama.com)（本地免费）

### 安装

```bash
# 从 PyPI 安装（推荐）
pip install wikigen

# 或从源码安装
git clone https://github.com/gitstq/wikigen.git
cd wikigen
pip install -e .
```

### 配置 LLM

```bash
# 使用 OpenAI（默认）
export OPENAI_API_KEY="sk-..."
wikigen config --set provider=openai model=gpt-4o-mini

# 使用 Anthropic Claude
export ANTHROPIC_API_KEY="sk-ant-..."
wikigen config --set provider=anthropic model=claude-3-haiku-20240307

# 使用 Ollama 本地模型（完全免费）
wikigen config --set provider=ollama model=llama3
```

### 三步体验

```bash
# 1. 从 URL 提取知识
wikigen add https://example.com/article

# 2. 搜索知识库
wikigen search "机器学习"

# 3. 构建 Wiki
wikigen build
```

---

## 📖 详细使用指南

### 添加知识片段

```bash
# 从 URL 添加（自动抓取网页内容）
wikigen add https://arxiv.org/abs/2304.01852

# 从本地文件添加
wikigen add README.md
wikigen add /path/to/document.txt

# 从 stdin 添加（管道）
cat article.txt | wikigen add
echo "RAG is a technique that combines retrieval with generation" | wikigen add

# 指定输出语言
wikigen add https://example.com --language en
```

### 搜索与浏览

```bash
# 关键词搜索
wikigen search "向量数据库"

# 标签过滤
wikigen search --tags python,llm

# 查看所有片段
wikigen list

# 详细模式
wikigen list --verbose

# 统计信息
wikigen stats
```

### 构建 Wiki

```bash
# 默认输出到 ./wiki 目录
wikigen build

# 指定输出目录
wikigen build --output ~/obsidian-vault/wikigen

# 禁用内链（纯文本输出）
wikigen build --no-links
```

构建后的目录结构：

```
wiki/
├── INDEX.md            # 主索引（按标签 + 时间）
├── fragments/          # 知识片段页面
│   ├── Python-指南.md
│   ├── 向量数据库原理.md
│   └── ...
└── tags/               # 标签索引页
    ├── python.md
    ├── llm.md
    └── ...
```

### 导出

```bash
# 导出为单文件 Markdown
wikigen export --format markdown -o all-knowledge.md

# 导出为 JSON（便于程序处理）
wikigen export --format json -o backup.json

# 导出为自包含 HTML（可直接浏览器打开）
wikigen export --format html -o knowledge.html
```

### 管道操作

```bash
# 批量处理多个 URL
cat urls.txt | xargs -I{} wikigen add {}

# 从 RSS/新闻流添加
curl -s "https://news.ycombinator.com/rss" | wikigen add

# 配合 jq 处理 JSON 导出
wikigen export --format json | jq '.fragments[] | .title'
```

### 配置管理

```bash
# 查看所有配置
wikigen config

# 修改配置
wikigen config --set language=en
wikigen config --set max_tokens=4096
wikigen config --set temperature=0.2

# 使用自定义 OpenAI 兼容端点（如 LM Studio、vLLM）
wikigen config --set api_base=http://localhost:1234/v1 provider=openai
```

---

## 💡 设计思路与迭代规划

### 设计理念

wikigen 的核心理念是 **"知识不应该只是被查询，而应该被理解和连接"**。

传统 RAG 系统是被动的——你问，它答。wikigen 是主动的——它读取原始内容，用 LLM 提炼结构，自动发现概念间的关联，生成互联的知识图谱，最终输出可以直接在 Obsidian 等工具中使用的 Markdown 文件。

### 技术选型原因

- **纯 Python 标准库**：零强制依赖，可在任何 Python 3.8+ 环境运行
- **本地 JSON 存储**：数据完全本地可控，无云端锁定
- **三 LLM 后端**：OpenAI（质量最高）/ Anthropic（均衡）/ Ollama（本地免费）
- **Obsidian 兼容**：`[[内链]]` 格式与最主流的本地笔记工具对齐

### 后续迭代计划

- [ ] 支持 PDF、EPUB 格式文件解析
- [ ] 语义相似度去重（避免添加重复知识）
- [ ] 向量嵌入本地搜索（无需 LLM 的快速搜索）
- [ ] Web UI（可选，保持 CLI 为主）
- [ ] GitHub Actions 集成模板（自动化知识积累）
- [ ] 批量导入 Markdown 目录

---

## 📦 打包与部署指南

wikigen 是纯 Python 工具库，无需打包可执行文件。

```bash
# 开发模式安装
pip install -e ".[dev]"

# 运行测试
pytest tests/ -v

# 构建分发包
python -m build

# 发布到 PyPI
twine upload dist/*
```

---

## 🤝 贡献指南

欢迎提交 PR！贡献前请：

1. Fork 本仓库
2. 创建功能分支：`git checkout -b feat/your-feature`
3. 提交遵循 Angular 规范：`feat: 新增功能` / `fix: 修复问题` / `docs: 文档更新`
4. 确保所有测试通过：`pytest tests/ -v`
5. 提交 Pull Request

Issue 反馈请使用 [GitHub Issues](https://github.com/gitstq/wikigen/issues)，描述清楚复现步骤和环境信息。

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源，可自由用于个人和商业项目。

---

<div align="center">
  <p>Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a></p>
  <p>
    <a href="README.zh-TW.md">繁體中文</a> ·
    <a href="README.en.md">English</a>
  </p>
</div>
