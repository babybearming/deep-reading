---
name: deep-reading
description: 深度阅读学术文献并生成图文并茂的 HTML 分析报告。从 6 个维度（科学问题与Gap、核心贡献、结果与讨论、局限性、图表解读、选题建议）系统拆解论文，每个论点附原文佐证和精确行号定位，自动提取 PDF 中的图表图片以 base64 嵌入 HTML，最终输出带侧边导航、彩色标签、引用块和对比表格的单文件 HTML。触发词：深度阅读、文献解读、论文分析、paper reading、deep reading、文献综述、讨论文、解读论文、paper analysis、拆解论文。
---

# Deep Reading — 学术文献深度阅读与 HTML 报告生成

对学术论文进行 6 维度系统拆解，生成带导航的精美 HTML 分析报告。**图表图片从 PDF 中提取并以 base64 嵌入 HTML**。

## 前置依赖

- `huashu-md-html` skill（用于 PDF→Markdown 转换）
- `PyMuPDF`（fitz）库（用于 PDF 图片提取，已安装）

## 输入

- 一个 PDF 论文文件（或已转好的 Markdown/文本文件）

## 工作流程

### Phase 1: 文献转换与图片提取

1. **PDF → Markdown**：用 `huashu-md-html` 的 `scripts/any_to_md.py` 将 PDF 转为 Markdown
2. **提取图片**：用本 skill 的 `scripts/extract_figures.py` 从 PDF 提取图片：
   ```
   python <skill>/scripts/extract_figures.py <pdf> --html
   ```
   输出 `<img src="data:image/png;base64,...">` 标签，可直接嵌入 HTML。
   - `--html` 模式：输出 base64 `<img>` 标签（推荐）
   - `--json` 模式：输出图片元数据（页码、尺寸）
   - `-o <dir>` 模式：保存图片文件到目录
   - `--min-width` / `--min-height`：过滤小图标（默认 200×100）
3. 完整通读 Markdown，记录所有关键段落的**行号**（1-based）

### Phase 2: 六维度分析

按以下 6 个维度逐一分析，**每个论点必须附原文英文引用 + 精确行号位置**：

#### 维度 1: 科学问题、Gap、研究不足与未来计划

- 明确论文要解决的**核心科学问题**
- 识别 **3-5 个研究空白 (Gap)**
- 总结现有研究的**不足**
- 提取作者提出的**未来研究方向**

#### 维度 2: 论文核心贡献

- 列举 **3-5 项主要贡献**
- 每项贡献用 1-2 句话概括 + 原文佐证

#### 维度 3: 结果与讨论

- 总结主要发现
- 提炼**关键论点**（通常 2-4 个）
- 记录重要的定量数据（如样本数、比例等）

#### 维度 4: 论文局限性

- **自述局限**：作者明确承认的
- **隐含局限**：从读者角度补充的

#### 维度 5: 图表逐一解读

- 对每个 Figure 和 Table：
  - **嵌入从 PDF 提取的原原图**（base64 `<img>` 标签）
  - 给出完整标题
  - 列出关键数据维度
  - 解读要点（趋势、异常、含义）
  - 引用原文中的相关描述

#### 维度 6: 选题建议（3 个）

基于识别的 Gap，提出 **3 个可行选题**：

- 每个选题需包含：标题、核心思路、Gap 对应、方法设计、可行性分析
- 覆盖不同可行性梯度：高 / 中 / 前沿探索
- 提供多维度对比表和综合推荐

### Phase 3: HTML 报告生成

使用 `assets/style.css` 中的样式模板，生成单文件自包含 HTML。

**结构要求：**
- 固定侧边导航栏（6 个 section，滚动追踪高亮）
- Hero 区域（论文标题、作者、核心统计数字）
- 每个维度一个 `<div class="section">` 区块
- 使用 `.card` 容器组织内容
- 原文引用使用 `.quote-block.en` + `.loc`（行号定位）
- 图表区域用 `.figure-box`，内部嵌入 `<img>` 标签展示原图
- 标签分类：`.tag-gap` / `.tag-result` / `.tag-limitation` / `.tag-insight`
- 选题建议使用 `.proposal` + `.proposal-badge`
- 对比表格使用 `.compare-table`
- 总结/推荐框使用 `.verdict-box` 或 `.warn-box`
- 底部 footer + IntersectionObserver 自动高亮导航

**图片嵌入要点：**
- Phase 1 中 `extract_figures.py --html` 的输出直接插入 `.figure-box` 内
- 每张图下方放解读文字和原文引用
- 图片样式：`max-width:100%; border-radius:8px; box-shadow:0 2px 8px rgba(0,0,0,.1);`

---

## ⚠️ Windows/PowerShell 编码陷阱（必读）

PowerShell 管道传递中文给 Python 时会导致**中文全部变成问号**。这是 Windows 环境下最关键的编码问题，必须使用「模板文件 + 组装脚本」的两步法来规避。

### ❌ 错误做法（中文会变成问号）

```
@'
# Python 代码中包含中文 HTML 内容
html = "<h1>科学问题</h1>"
pathlib.Path("output.html").write_text(html, encoding="utf-8")
'@ | python -
```

PowerShell 的 `| python -` 管道会将中文字符在传输过程中编码损坏，最终写入文件的中文全部变成 `????`。

### ✅ 正确做法：模板文件 + 组装脚本（两步法）

**核心思路**：中文 HTML 模板用 PowerShell `[System.IO.File]::WriteAllText()` 写入文件，再用纯 ASCII 的 Python 脚本读取模板、CSS、图片并组装。

#### Step A：用 PowerShell 写入中文 HTML 模板

模板中使用占位符 `PLACEHOLDER_CSS`、`PLACEHOLDER_FIG1` ~ `PLACEHOLDER_FIG7` 等标记需要替换的位置：

```powershell
$template = @'
<!DOCTYPE html>
<html>
<style>PLACEHOLDER_CSS</style>
<body>
  <h1>科学问题与Gap</h1>
  PLACEHOLDER_FIG1
</body>
</html>
'@

[System.IO.File]::WriteAllText(
    "template.html",
    $template,
    [System.Text.UTF8Encoding]::new($false)
)
```

**要点：**
- 必须使用 `[System.Text.UTF8Encoding]::new($false)`（无 BOM 的 UTF-8）
- 模板中的所有中文内容会正确保存
- 图片位置用 `PLACEHOLDER_FIG1` 等占位符

#### Step B：写一个纯 ASCII 的 Python 组装脚本

```powershell
$assembler = @"
import pathlib

template = pathlib.Path('template.html').read_text(encoding='utf-8')
css = pathlib.Path('style.css').read_text(encoding='utf-8')
figs_text = pathlib.Path('figures_html.txt').read_text(encoding='utf-8')

parts = figs_text.split('<div class="figure-img">')
figures = ['<div class="figure-img">' + p for p in parts[1:]]

html = template.replace('PLACEHOLDER_CSS', css)
for i in range(1, 8):
    html = html.replace('PLACEHOLDER_FIG' + str(i), figures[i])

pathlib.Path('output.html').write_text(html, encoding='utf-8')
"@

[System.IO.File]::WriteAllText("assemble.py", $assembler, [System.Text.UTF8Encoding]::new($false))
```

**要点：**
- Python 脚本本身只包含 ASCII 字符（Python 关键字、路径、方法调用）
- 所有中文内容都来自文件读取（`read_text`），不经过管道
- 脚本可以安全地用管道传递，因为不包含中文

#### Step C：运行组装脚本

```powershell
python assemble.py
```

#### 验证步骤

生成后必须验证中文完整性：

```python
test_chars = ['科学问题', '核心贡献', '结果与讨论', '局限性', '图表解读', '选题建议']
for c in test_chars:
    found = c in html
    print(f'  {c}: {"OK" if found else "MISSING!"}')
```

### 编码规则速查

| 场景 | 方法 | 中文安全？ |
|------|------|-----------|
| PowerShell WriteAllText 写文件 | 正确 | 安全 |
| PowerShell 管道传中文给 python - | 错误 | 会变成问号 |
| Python read_text 读文件 | 正确 | 安全 |
| Python 脚本内硬编码中文字面量 | 正确 | 安全（脚本文件本身是 UTF-8） |
| PowerShell 调用 python script.py | 正确 | 安全（不经过管道） |

---

## 引用格式规范

```html
<div class="quote-block en">
  [English原文引用]
  <span class="loc">[位置标注]</span>
</div>
```

位置标注规则：Markdown 行号 `L42` 或 `L75-79`；章节标注 `Abstract, MD L28-33`

## 质量检查清单

- [ ] 6 个维度全部覆盖
- [ ] 每个论点都有原文佐证 + 行号
- [ ] **PDF 中的图表图片已提取并嵌入 HTML**
- [ ] 选题建议覆盖高中低三档可行性
- [ ] 所有 HTML 标签正确闭合
- [ ] **中文内容完整显示（无问号乱码）**
- [ ] 在浏览器中验证渲染正常（含图片显示）
- [ ] 侧边导航滚动追踪功能正常
