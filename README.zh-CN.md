# Alkaid · 摇光

[English](./README.md) | **简体中文**

装在你自己电脑上的本地 AI 知识库，给律师、小微企业主和个人用。案卷、合同、制度、会议记录丢进一个文件夹，用你自己的话问一句，每个答案都标着出自哪份文件、第几行。

**官网：** <https://fuyaoai.github.io/alkaid/> —— 中文在 `/`，英文在 `/en/`。

![摇光问答台：答案里的出处指回原文那一行](./assets/qa.png)

## 下载

| 平台 | 版本 | 位置 |
|---|---|---|
| macOS（Apple 芯片：M1–M4） | v1.0.0 `.dmg` | [Releases](https://github.com/fuyaoai/alkaid/releases) |
| Windows 64 位（Windows 10 / 11） | 免安装 `.zip` | [Releases](https://github.com/fuyaoai/alkaid/releases) |
| Linux | 还没做 | — |

免费下载，内置 60 天体验授权，不用激活码，不用注册登录。问答需要一个大模型——接你自己的模型 API（或用本地 AI 硬件方案）。

## 界面

| 阅读页：原文一字未改，行号对得上 | 图谱：库里什么连着什么 |
|---|---|
| ![阅读页](./assets/library.png) | ![图谱](./assets/graph.png) |

## 怎么工作

1. **把资料丢进去。** PDF、Word、Excel、PPT、扫描件、录音，自动转成能读的文本。
2. **它自己归位。** 原文、案件卡片、当事人、时间线、要素表、主题、法条，一层层长出来；同一份材料被两处引用，它自己连成双链。
3. **问它，它给出处。** 答案每句都挂着出处，点一下翻到原文那一行。库里没有的，它直说没有，不拿漂亮话填空。
4. **答错了改一遍。** 「不对，我们的做法是这样」会写进库里，下次同一个问题就按你说的答。

## 你的数据在哪

- 文件、搜索索引和知识库都在你自己电脑的一个普通文件夹里——Markdown 加附件。没有账号，没有同步，没有埋点。
- 用云端大模型时，问题和你选中的原文片段会发给你自己配置的模型厂商。用本地模型（或本地 AI 硬件方案）时，资料不离开本机。
- 卸载软件不会删掉库文件夹，用 Obsidian 也能直接打开。

## 这个仓库

官网的源码。中英两版页面都是生成的——不要手工改 `index.html` 或 `en/index.html`。

| 路径 | 作用 |
|---|---|
| `src/template.html` | 中英两版共用的模板 |
| `i18n/zh.json`、`i18n/en.json` | 各语言的文案 |
| `build.py` | 模板 + 文案 → `index.html`（中文）与 `en/index.html`（英文） |
| `index.html`、`en/index.html` | 生成结果——要改就改模板或 JSON |
| `assets/` | 官网上用的截图 |
| `tools/check.mjs` | 渲染后站点的浏览器检查脚本 |
| `.nojekyll` | 让 GitHub Pages 原样发布这个目录 |

## 本地预览

```bash
python3 build.py                       # 渲染两版
python3 -m http.server 8099            # 然后打开 http://127.0.0.1:8099/
```

## 检查

```bash
python3 build.py --check               # 占位符残留、缺键、串语言正文
PLAYWRIGHT_MODULE=/path/to/playwright/index.js node tools/check.mjs
```

`tools/check.mjs` 需要先起着预览服务器。它从 `$PLAYWRIGHT_MODULE`（或常规的 `playwright` 安装）加载 Playwright，驱动本机 Chrome，断言：console 零报错、零 404、语言能来回切换、四档宽度无横向滚动、下载下拉、FAQ 折叠、移动端菜单。

## 现状

- 客户端界面目前是中文优先，英文界面在做了。官网中英双语。
- macOS（Apple 芯片）是主版本，Windows 64 位是免安装版。

## 授权

暂时没有单独的授权文件：站点文案、模板和截图都是作者自己的。页面上提到的第三方模型与工具归各自所有者。
