# 摇光官网（alkaid-site）

静态站，无构建依赖、无框架。**中英双版**：一个模板渲染两套页面，结构永不漂移。

| 文件 | 是什么 |
|---|---|
| `src/template.html` | 唯一的版式真源（含 `{{key}}` 占位符，**不要手改 index.html**） |
| `i18n/zh.json` / `i18n/en.json` | 文案真源，205 个键一一对应 |
| `build.py` | 渲染器：模板 + 两份 JSON → `index.html` + `en/index.html` |
| `tools/check.mjs` | 验收探针：真浏览器逐条断言 |
| `DESIGN.md` | 设计规格（色/字/间距/组件/双语规则） |
| `assets/*.png` | 三张产品真实界面截图（已脱敏） |

---

## 改东西的顺序

```bash
# 改文案 → 只动 i18n/*.json
# 改版式 → 只动 src/template.html
python3 build.py --check     # 渲染 + 自检（缺键会硬报错，不静默填空）
node tools/check.mjs         # 真浏览器验收（需先起服务）
```

看效果：`python3 -m http.server 8099` → http://127.0.0.1:8099/ （英文 `/en/`）

**别直接编辑 `index.html` / `en/index.html`** —— 它们是渲染产物，下次 `build.py` 会覆盖。

### 换版本号要改的三处（漏一处就前后不一致）
1. `i18n/zh.json` + `i18n/en.json` 的 `hero.meta[0]`
2. `build.py` 的 `DOWNLOAD_URLS`（渲染下载卡）+ `src/template.html` 里 `<script>` 的 `DOWNLOADS`（hero 下拉）
3. 下载卡 `meta` 文案里的版本号与包大小（`download.cards[].meta`）

---

## 2026-12-07 第二轮：整站瘦身 + 视觉层次

- **文案瘦身**：`i18n/*.json` 全量重写，去掉铺垫句和重复表述（例：「市面上的 AI 都能给你一段读起来很有道理的答案」→「很多 AI 都能给你一段读起来很对的话」；`library.sub` 从 80 字压到 34 字）。**口径纪律不变**：所有数字（8 分区 / 65 份文档 / 68 节点 / 66 归属 / 209 双链 / 1.3B / 1.7GB / 226MB / 82 秒 / 60 天）与旧版一致，改数字必须先核真源。
- **新增视觉元素**（都写进 `build.py` 的 `I` 图标库，线宽 1.9 / 24 栅格，全站同一套）：
  - 每个区块的 `.kicker` 加一条赤陶短标记线（居中标题左右各一条）
  - `.trust` / `.points` / `.strip` / `.uses` / `.fmt` / `.recog` 全部卡片化（1px 线 + 纸底 + hover 上浮 2px）
  - `.steps` 改成时间线：每栏顶线 + 线上一颗圆点，hover 圆点填实
  - 新增 `.stats` 数字条（library / graph 各三条），滚到时从 0 数上去，900ms 缓出
  - `uses` 底部免责改成图标 + 一行小字
- **新增动效**（`prefers-reduced-motion` 全量降级，已验）：同组错峰入场 `data-d="0..3"`（80ms 一档，最多 4 档）；截图框 hover 阴影加深；卡片 hover 上浮。
- **踩到的三个坑**：
  1. 数字滚动中途截图会截到「64 / 202」这类中间值 —— 截图前要等 1.5s；`reduced-motion` 下直接给终值。
  2. `steps` 第一版用 `::before` 画栏间连线，三栏等分时线会穿到隔壁文字上 → 改成「每栏自己的顶线 + 圆点」。
  3. `build.py` 里 `stag()` / `I` 定义在 `trustItems` **之后**，引用报 `NameError: free variable` —— 先定义再用的顺序不能反。

## 验收（`tools/check.mjs` 查什么）

37 项断言：两版 console 零报错 / 零 4xx / 三张图真加载 / lang 属性 / 区块清单 / 375·768·1024·1440 无横向滚动 / 下载下拉开合 + Esc / 下载直链版本号 / FAQ 折叠 / 语言切换双向可达 / 移动端汉堡菜单 / 两版区块数一致。

**探针抓到的真 bug（2026-12-07，记着别再犯）**：
- 渲染器对复合块（`*Items`/`*Cards`）做了 HTML 转义，把 `<details>` 整块变成文本 → FAQ 渲染成 0 条。修法：复合块不转义，纯文本才转义。
- FAQ 文本被转义成一行长串 → 375px 横向溢出 188px。同一根因。
- 「如实说：」在模板 `<b>` 和 JSON `note` 里各写一遍 → 页面显示两次。修法：只在模板里写前缀。

---

## 上线

```bash
bash 发布.sh            # dry-run
bash 发布.sh --yes      # 真发布到 github.com/fuyaoai/alkaid（GitHub Pages）
```

⚠️ **发布前必须先修 `发布.sh` 的两个路径**：它还指向已搬走的 `workspace/kb-portal/electron/dist-*`，实际在 `workspace/摇光/源码/electron/dist-*`。现在跑会直接 die。

两个硬约束（别再犯）：
1. **绝不 `gh repo create --source=.`** —— 本目录嵌在 Fuyao 私有仓库里，那样会把整个私有仓库推上公网。必须走 stage 干净目录。
2. **一律带 `GH_TOKEN`（fuyaoai）**，commit 邮箱 `fuyaoai@users.noreply.github.com`。

发布还要把 `en/` 目录一起 rsync 进 stage（当前脚本只拷 `index.html` + `assets` + `README`，**英文版会漏发**）。

---

## 内容纪律（反 slop 硬门）

**没有真实内容就不放那个模块。** 竞品站 mausbot.com 有、而摇光**一个真实数据都没有**的四块，重构时全砍了：
用户证言墙 / Discord 社区 / 合作伙伴 logo / 三档定价表。

页面上的数字必须与 `assets/` 截图一致（截图是产品自己显示的数）：**8 个分区 · 65 份文档 · 68 个节点 · 66 条归属 · 209 条双链**。
（`grep` 演示库会数出 290 条链接——那是"链接出现次数"，界面上的 209 是产品自己的口径，别拿 grep 去"纠正"它。）

## 诚实边界（写进页面了，别在营销里模糊掉）

- 「资料不上传」= 库文件/索引/日志不出本机；**问答时那句话 + 检索到的几段原文会发给模型厂商**（页面 how.note 与 FAQ 第一条都写了）
- 留痕与逐字比对是 **agent 出口前调用脚本**，不是内核强制、不可绕过（`proof.note` 写了）
- 录音转写 Windows 需用户自己下模型；识别增强只有 macOS（`formats.note` 写了）
- 英文页注明了「产品界面目前只有中文」（`hero.shotCap`）

## 版本口径（2026-12-07 起）

**mac 跟页面版本，Windows 允许落后一版——各写各的直链，不共用一个变量。**

| 平台 | 版本 | 直链 |
|---|---|---|
| macOS | **v1.0.0**（147 MB dmg） | `releases/download/v1.0.0/Alkaid-1.0.0-arm64.dmg` |
| Windows | v0.20.31（156 MB zip） | `releases/download/v0.20.31/Alkaid-0.20.31-win32-x64.zip` |

Windows 停在 0.20.31 的原因：1.0.0 跨平台只验过 mac（dmg 11-28 打包 + 包内 smoke 过），**Windows 侧 1.0.0 没有真机验证过**（1.0.0 动了会话层 `set_model`）。页面上如实写了「正在真机验证，验完就换包」。验完要换包，改三处：
1. `i18n/{zh,en}.json` → `download.cards[1].meta` / `.alt`
2. `build.py` 的 `DOWNLOAD_URLS["win"]`
3. `src/template.html` `<script>` 里的 `DOWNLOADS.win`

## 发布记录的坑（2026-12-07）

- **语言切换必须用相对路径**：`lang.otherPath` 写成 `/en/` 在本地没事，上线到 `/alkaid/` 子路径下会跳到域名根 `https://fuyaoai.github.io/en/`（404）。必须是 `en/` / `../`。**本地 37 项全绿也测不出来——必须拿 `BASE=https://…` 跑一遍探针。**
- `发布.sh` 的三处修复（已在脚本里）：包路径从 `workspace/kb-portal` 改到 `workspace/摇光/源码`；rsync 补上 `en/` + `i18n/`（否则英文版漏发）；版本号改从 mac 直链解析（原来的 `v0.20.x` 正则对 v1.0.0 直接失效）。
