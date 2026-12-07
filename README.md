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

## 版本口径

页面写 **v0.20.31**（线上 Release 真实可下的最新版）。本地已有的 1.0.0（思考强度 / 压缩 / 模型能力识别）**不在 0.20.31 包里**，所以页面没写这些能力——等 1.0.0 传上 Release 再加。
