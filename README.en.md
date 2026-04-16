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

<p><strong>CLI-first LLM Knowledge Extraction &amp; Wiki Builder</strong></p>
<p>One command to transform any URL, file, or text into a structured, interlinked Markdown knowledge base</p>

</div>

---

## 🎉 About wikigen

**wikigen** is an independently developed **CLI knowledge extraction and wiki building tool**, inspired by [Andrej Karpathy's LLM Wiki pattern](https://github.com/nashsu/llm_wiki).

### Problems It Solves

- 📰 Knowledge gets lost after reading articles — no structured capture
- 🗂️ Manual note-taking is tedious, and maintaining internal links is a nightmare
- 🖥️ Existing tools (Obsidian, Notion) require a GUI — unusable in servers or scripts
- 🤖 Traditional RAG can only "retrieve" — it can't "understand" or "structure" knowledge

### What Makes wikigen Different

| Feature | llm_wiki (original) | **wikigen (this project)** |
|---------|---------------------|---------------------------|
| Interface | Electron desktop app | **Pure CLI, zero GUI** |
| Install | Download installer | **pip install wikigen** |
| Environments | Desktop only | **Desktop + Server + CI/CD + Scripts** |
| Dependencies | Electron + many | **Zero mandatory deps (pure stdlib)** |
| Internal links | None | **Auto `[[Obsidian-compatible]]` links** |
| Export formats | Single | **Markdown / JSON / HTML** |
| Unix pipes | No | **Full pipeline support** |
| LLM backends | Fixed | **OpenAI / Anthropic / Ollama** |

---

## ✨ Core Features

- 🌐 **Multi-source input** — URL scraping, local file reading, stdin pipe
- 🧠 **LLM-powered parsing** — Auto-extracts title, summary, tags, concepts, key points
- 🔗 **Obsidian-compatible links** — Automatically replaces related concepts with `[[wiki links]]`
- 🏷️ **Tag system** — Auto-categorizes tags, generates tag index pages
- 💾 **Local JSON storage** — Zero database dependency, 100% local data ownership
- 📦 **Multi-format export** — Single Markdown file, JSON data pack, self-contained HTML
- ⚡ **Zero mandatory dependencies** — Pure Python stdlib, no `pip install` required
- 🔀 **Multiple LLM backends** — OpenAI API / Anthropic Claude / Ollama local models
- 📡 **Unix pipeline friendly** — Works seamlessly in scripts, cron jobs, CI/CD

---

## 🚀 Quick Start

### Requirements

- Python 3.8+
- An LLM API key: [OpenAI](https://platform.openai.com/api-keys) / [Anthropic](https://console.anthropic.com/) / [Ollama](https://ollama.com) (free local)

### Installation

```bash
# Install from PyPI (recommended)
pip install wikigen

# Or install from source
git clone https://github.com/gitstq/wikigen.git
cd wikigen
pip install -e .
```

### Configure Your LLM

```bash
# OpenAI (default)
export OPENAI_API_KEY="sk-..."
wikigen config --set provider=openai model=gpt-4o-mini

# Anthropic Claude
export ANTHROPIC_API_KEY="sk-ant-..."
wikigen config --set provider=anthropic model=claude-3-haiku-20240307

# Ollama (free, runs locally)
wikigen config --set provider=ollama model=llama3
```

### 3-Step Demo

```bash
# 1. Extract knowledge from a URL
wikigen add https://example.com/article

# 2. Search your knowledge base
wikigen search "machine learning"

# 3. Build your wiki
wikigen build
```

---

## 📖 Detailed Usage Guide

### Adding Knowledge Fragments

```bash
# From a URL (auto-fetches and strips HTML)
wikigen add https://arxiv.org/abs/2304.01852

# From a local file
wikigen add README.md
wikigen add /path/to/document.txt

# From stdin (pipe)
cat article.txt | wikigen add
echo "RAG combines retrieval with generation" | wikigen add

# Specify output language
wikigen add https://example.com --language en
```

### Searching & Browsing

```bash
# Keyword search
wikigen search "vector database"

# Filter by tags
wikigen search --tags python,llm

# List all fragments
wikigen list

# Verbose mode (show full details)
wikigen list --verbose

# Statistics overview
wikigen stats
```

### Building Your Wiki

```bash
# Default: output to ./wiki
wikigen build

# Custom output directory (works with Obsidian vaults!)
wikigen build --output ~/obsidian-vault/wikigen

# Disable internal links (plain text output)
wikigen build --no-links
```

Output structure:

```
wiki/
├── INDEX.md            # Main index (by tag + chronological)
├── fragments/          # Individual knowledge pages
│   ├── Python-Guide.md
│   ├── Vector-Database-Basics.md
│   └── ...
└── tags/               # Tag index pages
    ├── python.md
    ├── llm.md
    └── ...
```

### Exporting

```bash
# Export as a single Markdown file
wikigen export --format markdown -o all-knowledge.md

# Export as JSON (for programmatic use)
wikigen export --format json -o backup.json

# Export as self-contained HTML (open in any browser)
wikigen export --format html -o knowledge.html
```

### Pipeline Usage

```bash
# Batch process multiple URLs
cat urls.txt | xargs -I{} wikigen add {}

# Combine with jq to process JSON export
wikigen export --format json | jq '.fragments[] | .title'

# RSS feed integration
curl -s "https://hnrss.org/frontpage" | wikigen add
```

### Configuration

```bash
# View all settings
wikigen config

# Change settings
wikigen config --set language=en
wikigen config --set max_tokens=4096
wikigen config --set temperature=0.2

# Use custom OpenAI-compatible endpoint (LM Studio, vLLM, etc.)
wikigen config --set api_base=http://localhost:1234/v1 provider=openai
```

---

## 💡 Design Philosophy & Roadmap

### Why wikigen?

The core belief behind wikigen: **knowledge shouldn't just be retrieved — it should be understood and connected.**

Traditional RAG is reactive. You ask, it answers. wikigen is proactive — it reads raw content, uses an LLM to distill structure, automatically discovers conceptual relationships, and outputs a richly interlinked knowledge graph as standard Markdown files.

The result is a personal knowledge base you actually own, in a format that works with any tool (Obsidian, VS Code, GitBook, etc.), stored entirely on your machine.

### Technical Decisions

- **Pure Python stdlib**: Zero mandatory dependencies — runs on any Python 3.8+ installation
- **Local JSON storage**: Your data never leaves your machine
- **3 LLM backends**: OpenAI (best quality) / Anthropic (balanced) / Ollama (free local)
- **Obsidian-compatible**: `[[wiki links]]` align with the most popular local note-taking ecosystem

### Roadmap

- [ ] PDF and EPUB file support
- [ ] Semantic deduplication (skip near-duplicate knowledge)
- [ ] Local vector embedding search (fast search without LLM)
- [ ] Optional Web UI (CLI remains primary)
- [ ] GitHub Actions template for automated knowledge capture
- [ ] Bulk import from Markdown directories

---

## 📦 Build & Deployment

wikigen is a pure Python library — no binary packaging needed.

```bash
# Install in development mode
pip install -e ".[dev]"

# Run the full test suite
pytest tests/ -v

# Build distribution packages
python -m build

# Publish to PyPI
twine upload dist/*
```

---

## 🤝 Contributing

Contributions are welcome! Before submitting:

1. Fork the repository
2. Create a feature branch: `git checkout -b feat/your-feature`
3. Follow Angular commit conventions: `feat:` / `fix:` / `docs:` / `refactor:`
4. Ensure all tests pass: `pytest tests/ -v`
5. Submit a Pull Request

Please use [GitHub Issues](https://github.com/gitstq/wikigen/issues) for bug reports and feature requests. Include reproduction steps and your environment details.

---

## 📄 License

This project is licensed under the [MIT License](LICENSE) — free to use for personal and commercial projects.

---

<div align="center">
  <p>Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a></p>
  <p>
    <a href="README.md">简体中文</a> ·
    <a href="README.zh-TW.md">繁體中文</a>
  </p>
</div>
