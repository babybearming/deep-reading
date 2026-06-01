# Deep Reading — 学术文献深度阅读与 HTML 报告生成

[English](#english) | 中文

对学术论文进行 **6 维度系统拆解**，生成带侧边导航的精美 HTML 分析报告。图表图片从 PDF 中提取并以 base64 嵌入 HTML，最终输出单文件自包含报告。

---

## 功能特性

- 📖 **6 维度系统分析**：科学问题与 Gap、核心贡献、结果与讨论、局限性、图表解读、选题建议
- 🖼️ **PDF 图表自动提取**：从论文 PDF 中提取图片，以 base64 嵌入 HTML
- 📝 **精确行号定位**：每个论点附原文佐证和精确行号引用
- 🎨 **精美 HTML 输出**：侧边导航、彩色标签、引用块、对比表格
- 📄 **单文件输出**：所有内容内联在一个 HTML 文件中，便于分享

## 前置依赖

- [`huashu-md-html`](https://github.com/alchaincyf/huashu-md-html) skill（用于 PDF → Markdown 转换）
- `PyMuPDF`（fitz）库（用于 PDF 图片提取）

## 文件结构

```
deep-reading/
├── SKILL.md                    # Skill 主文件（工作流定义）
├── agents/
│   └── openai.yaml             # OpenAI Agent 配置
├── assets/
│   └── style.css               # HTML 报告样式
└── scripts/
    └── extract_figures.py      # PDF 图片提取脚本
```

## 使用方法

### 1. 提取 PDF 图片

```bash
python scripts/extract_figures.py <paper.pdf> --html
```

支持模式：
- `--html`：输出 base64 `<img>` 标签（推荐，可直接嵌入 HTML）
- `--json`：输出图片元数据（页码、尺寸）
- `-o <dir>`：保存图片文件到指定目录
- `--min-width 200 --min-height 100`：过滤小图标（默认值）

### 2. 完整工作流

在 Codex 中触发以下关键词即可启动：

> 深度阅读、文献解读、论文分析、paper reading、deep reading、文献综述、解读论文

## 分析维度

| 维度 | 内容 |
|------|------|
| 科学问题与 Gap | 核心问题识别、研究空白、未来方向 |
| 核心贡献 | 3-5 项主要贡献，附原文佐证 |
| 结果与讨论 | 关键发现、数据支撑、与前人对比 |
| 局限性 | 作者自述 + 你发现的额外局限 |
| 图表解读 | 关键图表的详细分析 |
| 选题建议 | 基于论文 Gap 的后续研究方向 |

---

## English

Deep-reading academic papers with **6-dimension systematic analysis**, generating beautiful HTML reports with sidebar navigation.

- Automatic figure extraction from PDF via PyMuPDF
- Base64-embedded images in self-contained single-file HTML
- Precise line-number citations for every argument
- Trigger words: `deep reading`, `paper reading`, `paper analysis`
