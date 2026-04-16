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

<p><strong>命令列優先的 LLM 知識提取 & Wiki 自動建構工具</strong></p>
<p>一條命令，將任意 URL / 檔案 / 文字轉化為結構化、互聯的 Markdown 知識庫</p>

</div>

---

## 🎉 專案介紹

**wikigen** 是一個受 [Andrej Karpathy LLM Wiki 模式](https://github.com/nashsu/llm_wiki)啟發，獨立自研的**命令列知識提取與 Wiki 建構工具**。

### 解決的核心痛點

- 📰 看完文章/文件後沒有沉澱，知識散落四處
- 🗂️ 手動整理筆記耗時費力，難以維護內鏈
- 🖥️ 現有工具（如 Obsidian、Notion）需要圖形介面，無法在伺服器/腳本中使用
- 🤖 傳統 RAG 只會「查詢」，不會「理解」和「結構化」知識

### 自研差異化亮點

| 對比維度 | llm_wiki（原專案） | **wikigen（本專案）** |
|---------|-----------------|-------------------|
| 執行方式 | Electron 桌面應用 | **純 CLI，零 GUI 依賴** |
| 安裝方式 | 下載安裝包 | **pip install wikigen** |
| 執行環境 | 僅桌面 | **桌面 + 伺服器 + CI/CD + 腳本** |
| 外部依賴 | Electron + 多依賴 | **零強制依賴（純 Python 標準函式庫）** |
| 內鏈生成 | 無 | **自動 `[[Obsidian 相容]]` 內鏈** |
| 匯出格式 | 單一 | **Markdown / JSON / HTML 三格式** |
| 管道支援 | 無 | **Unix 管道全支援** |
| LLM 後端 | 固定 | **OpenAI / Anthropic / Ollama 可切換** |

---

## ✨ 核心特性

- 🌐 **多源輸入** — 支援 URL 抓取、本地檔案讀取、stdin 管道輸入
- 🧠 **LLM 智能解析** — 自動提取標題、摘要、標籤、核心概念、要點
- 🔗 **Obsidian 內鏈** — 自動將相關概念替換為 `[[內鏈]]` 格式，與 Obsidian 100% 相容
- 🏷️ **標籤體系** — 自動歸類標籤，生成標籤索引頁
- 💾 **本地 JSON 儲存** — 零資料庫依賴，資料完全本地可控
- 📦 **多格式匯出** — 一鍵匯出 Markdown 單檔、JSON 資料包、自包含 HTML
- ⚡ **零強制依賴** — 純 Python 標準函式庫，無需 `pip install` 任何第三方套件
- 🔀 **多 LLM 後端** — 支援 OpenAI API / Anthropic Claude / Ollama 本地模型
- 📡 **Unix 管道友好** — 完整支援管道操作，可嵌入腳本和 CI/CD

---

## 🚀 快速開始

### 環境需求

- Python 3.8+
- 任意 LLM API Key：[OpenAI](https://platform.openai.com/api-keys) / [Anthropic](https://console.anthropic.com/) / [Ollama](https://ollama.com)（本地免費）

### 安裝

```bash
# 從 PyPI 安裝（推薦）
pip install wikigen

# 或從原始碼安裝
git clone https://github.com/gitstq/wikigen.git
cd wikigen
pip install -e .
```

### 設定 LLM

```bash
# 使用 OpenAI（預設）
export OPENAI_API_KEY="sk-..."
wikigen config --set provider=openai model=gpt-4o-mini

# 使用 Anthropic Claude
export ANTHROPIC_API_KEY="sk-ant-..."
wikigen config --set provider=anthropic model=claude-3-haiku-20240307

# 使用 Ollama 本地模型（完全免費）
wikigen config --set provider=ollama model=llama3
```

### 三步體驗

```bash
# 1. 從 URL 提取知識
wikigen add https://example.com/article

# 2. 搜尋知識庫
wikigen search "機器學習"

# 3. 建構 Wiki
wikigen build
```

---

## 📖 詳細使用指南

### 新增知識片段

```bash
# 從 URL 新增（自動抓取網頁內容）
wikigen add https://arxiv.org/abs/2304.01852

# 從本地檔案新增
wikigen add README.md
wikigen add /path/to/document.txt

# 從 stdin 新增（管道）
cat article.txt | wikigen add
echo "RAG 是結合檢索與生成的技術" | wikigen add

# 指定輸出語言
wikigen add https://example.com --language en
```

### 搜尋與瀏覽

```bash
# 關鍵字搜尋
wikigen search "向量資料庫"

# 標籤過濾
wikigen search --tags python,llm

# 查看所有片段
wikigen list

# 詳細模式
wikigen list --verbose

# 統計資訊
wikigen stats
```

### 建構 Wiki

```bash
# 預設輸出到 ./wiki 目錄
wikigen build

# 指定輸出目錄
wikigen build --output ~/obsidian-vault/wikigen

# 停用內鏈（純文字輸出）
wikigen build --no-links
```

建構後的目錄結構：

```
wiki/
├── INDEX.md            # 主索引（按標籤 + 時間）
├── fragments/          # 知識片段頁面
│   ├── Python-指南.md
│   ├── 向量資料庫原理.md
│   └── ...
└── tags/               # 標籤索引頁
    ├── python.md
    ├── llm.md
    └── ...
```

### 匯出

```bash
# 匯出為單檔 Markdown
wikigen export --format markdown -o all-knowledge.md

# 匯出為 JSON（便於程式處理）
wikigen export --format json -o backup.json

# 匯出為自包含 HTML（可直接以瀏覽器開啟）
wikigen export --format html -o knowledge.html
```

### 管道操作

```bash
# 批次處理多個 URL
cat urls.txt | xargs -I{} wikigen add {}

# 配合 jq 處理 JSON 匯出
wikigen export --format json | jq '.fragments[] | .title'
```

---

## 💡 設計理念與迭代規劃

### 設計理念

wikigen 的核心理念是 **「知識不應該只是被查詢，而應該被理解和連結」**。

傳統 RAG 系統是被動的——你問，它答。wikigen 是主動的——它讀取原始內容，用 LLM 提煉結構，自動發現概念間的關聯，生成互聯的知識圖譜，最終輸出可以直接在 Obsidian 等工具中使用的 Markdown 檔案。

### 後續迭代計畫

- [ ] 支援 PDF、EPUB 格式檔案解析
- [ ] 語意相似度去重（避免新增重複知識）
- [ ] 向量嵌入本地搜尋（無需 LLM 的快速搜尋）
- [ ] Web UI（可選，保持 CLI 為主）
- [ ] GitHub Actions 整合範本

---

## 📦 打包與部署指南

wikigen 是純 Python 工具庫，無需打包可執行檔。

```bash
# 開發模式安裝
pip install -e ".[dev]"

# 執行測試
pytest tests/ -v

# 建構發佈套件
python -m build
```

---

## 🤝 貢獻指南

歡迎提交 PR！貢獻前請：

1. Fork 本儲存庫
2. 建立功能分支：`git checkout -b feat/your-feature`
3. 提交遵循 Angular 規範：`feat: 新增功能` / `fix: 修復問題` / `docs: 文件更新`
4. 確保所有測試通過：`pytest tests/ -v`
5. 提交 Pull Request

---

## 📄 開源授權

本專案基於 [MIT License](LICENSE) 開源，可自由用於個人和商業專案。

---

<div align="center">
  <p>Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a></p>
  <p>
    <a href="README.md">简体中文</a> ·
    <a href="README.en.md">English</a>
  </p>
</div>
