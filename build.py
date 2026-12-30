#!/usr/bin/env python3
"""摇光官网渲染器：src/template.html + i18n/{zh,en}.json → index.html（中文）+ en/index.html（英文）。

为什么要有它：两版页面共用一个模板，结构永不漂移。改文案只改 i18n/*.json，
改版式只改 src/template.html；渲染出来的东西不进 git 手工维护。

用法：python3 build.py            # 渲染两版
      python3 build.py --check    # 渲染 + 自检（占位符残留 / 缺键 / 未翻译）
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TPL = HERE / "src" / "template.html"
I18N = HERE / "i18n"
SITE = "https://fuyaoai.github.io/alkaid"

# 模板里用到的、但不在 i18n JSON 里的少量「每版不同」常量。
# 放这里是为了让模板保持一套，值按语言给。
EXTRA = {
    "zh": {
        "lang": "zh-CN",
        "ogLocale": "zh_CN",
        "ogLocaleAlt": "en_US",
        "otherLang": "en",
        "canonical": f"{SITE}/",
        "otherCanonical": f"{SITE}/en/",
        "defaultCanonical": f"{SITE}/",
        "assetBase": "",
        "brandName": "摇光",
        "brandLatin": "Alkaid",
        "hereLabel": "本机",
        "linuxLabel": "开发中",
        "dlLabelMac": "下载 macOS 版",
        "dlLabelWin": "下载 Windows 版",
        "honestLabel": "如实说：",
    },
    "en": {
        "lang": "en",
        "ogLocale": "en_US",
        "ogLocaleAlt": "zh_CN",
        "otherLang": "zh-CN",
        "canonical": f"{SITE}/en/",
        "otherCanonical": f"{SITE}/",
        "defaultCanonical": f"{SITE}/",
        "assetBase": "../",
        "brandName": "Alkaid",
        "brandLatin": "Local AI knowledge base",
        "hereLabel": "this machine",
        "linuxLabel": "in progress",
        "dlLabelMac": "Download for macOS",
        "dlLabelWin": "Download for Windows",
        "honestLabel": "In fairness:",
    },
}


def get(d, path):
    """按 'a.b.0.c' 取值；缺了就报错，不静默填空。"""
    cur = d
    for part in path.split("."):
        if isinstance(cur, list):
            cur = cur[int(part)]
        else:
            cur = cur[part]
    return cur


def esc(s):
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def render_blocks(t, x):
    """把 {{blockName}} 这类复合块换成拼好的 HTML。"""
    out = {}

    out["metaLine"] = "".join(f"<span>{esc(v)}</span>" for v in x["hero"]["meta"])

    # 统一图标库：线宽 1.9、24 栅格、全站同一套（DESIGN.md §9：禁 emoji 当图标）
    def icon(body, fill=False):
        attrs = 'fill="currentColor"' if fill else (
            'fill="none" stroke="currentColor" stroke-width="1.9" '
            'stroke-linecap="round" stroke-linejoin="round"'
        )
        return f'<svg viewBox="0 0 24 24" {attrs} aria-hidden="true">{body}</svg>'

    I = {
        # 说到行号 / 留痕：带行号的文档
        "lines": icon('<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="M9 12h6M9 15.5h6M9 19h3"/>'),
        # 库里没有就说没有 / 拒答：空集
        "empty": icon('<circle cx="12" cy="12" r="8.5"/><path d="m8.6 8.6 6.8 6.8"/>'),
        # 本地：磁盘
        "disk": icon('<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M7 15h4"/><circle cx="16.6" cy="15" r="1"/>'),
        # 记住：回环
        "loop": icon('<path d="M4 12a8 8 0 0 1 13.7-5.6L20 8.8"/><path d="M20 4v4.8h-4.8"/><path d="M20 12a8 8 0 0 1-13.7 5.6L4 15.2"/><path d="M4 20v-4.8h4.8"/>'),
        # 逐字比对：两列对齐
        "diff": icon('<path d="M9 4v16M15 4v16M4 9h5M4 15h5M15 9h5M15 15h5"/>'),
        # 缺口/待办：清单
        "list": icon('<path d="M9 6h11M9 12h11M9 18h11"/><path d="M4 6h.01M4 12h.01M4 18h.01"/>'),
        # 用户群
        "people": icon('<circle cx="9" cy="8" r="3.2"/><path d="M3 20a6 6 0 0 1 12 0"/><path d="M16 5.2a3.2 3.2 0 0 1 0 5.6M18 14.4a6 6 0 0 1 3 5.6"/>'),
        # 扫描件
        "scan": icon('<path d="M4 8V6a2 2 0 0 1 2-2h2M16 4h2a2 2 0 0 1 2 2v2M20 16v2a2 2 0 0 1-2 2h-2M8 20H6a2 2 0 0 1-2-2v-2"/><path d="M4 12h16"/>'),
        # 模型/推理
        "spark": icon('<path d="M12 3v3M12 18v3M3 12h3M18 12h3"/><circle cx="12" cy="12" r="4.5"/>'),
        # 音频
        "wave": icon('<path d="M4 10v4M8 7v10M12 4v16M16 7v10M20 10v4"/>'),
        # 图片
        "image": icon('<rect x="3" y="4" width="18" height="16" rx="2"/><path d="m3 16 5-5 4 4 3-3 6 6"/><circle cx="9" cy="9" r="1.4"/>'),
        # 文档
        "doc": icon('<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="M9 13h6M9 17h4"/>'),
        # 警示
        "alert": icon('<path d="M12 4.5 3.2 19.5h17.6z"/><path d="M12 10v4M12 17h.01"/>'),
        # 麦克风（语音）
        "mic": icon('<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21"/>'),
        # 无上报：闭眼
        "eye": icon('<path d="M3 12s3.4-6 9-6 9 6 9 6-3.4 6-9 6-9-6-9-6z"/><path d="m4.5 19.5 15-15"/>'),
        # 离线：断网
        "offline": icon('<path d="M3 3l18 18"/><path d="M5 12.5a10 10 0 0 1 3.4-2.4M9.5 16a5 5 0 0 1 5 0M12 20h.01"/><path d="M19 12.5a10 10 0 0 0-4.6-2.9"/>'),
    }

    # 同组依次进场：最多 4 档，80ms 一档
    def stag(n):
        return f' data-d="{n}"' if n else ""

    trust_icons = ["people", "eye", "disk", "offline"]
    out["trustItems"] = "\n      ".join(
        f'<div class="trust-item rise"{stag(n)}>{I[ic]}<div><div class="k">{esc(i["k"])}</div>'
        f'<div class="v">{esc(i["v"])}</div></div></div>'
        for n, (i, ic) in enumerate(zip(x["trust"], trust_icons))
    )

    out["whyPoints"] = "\n        ".join(
        f'<div class="point rise"{stag(n % 4)}><div class="idx">{I[ic]}{esc(p["idx"])}</div>'
        f'<h3>{esc(p["h3"])}</h3><p>{esc(p["p"])}</p></div>'
        for n, (p, ic) in enumerate(zip(x["why"]["points"], ["lines", "empty", "disk", "loop"]))
    )

    out["proofItems"] = "\n        ".join(
        f'<div class="strip-item rise"{stag(n)}><div class="strip-k">{I[ic]}{esc(i["k"])}</div>'
        f'<h3>{esc(i["h3"])}</h3><p>{esc(i["p"])}</p></div>'
        for n, (i, ic) in enumerate(zip(x["proof"]["items"], ["lines", "diff", "list"]))
    )

    def stats_block(items):
        return "\n        ".join(
            f'<div class="stat rise"{stag(n)}><div class="n" data-to="{esc(s["n"])}">{esc(s["n"])}</div>'
            f'<div class="l">{esc(s["label"])}</div></div>'
            for n, s in enumerate(items)
        )

    out["libraryStats"] = stats_block(x["library"]["stats"])
    out["graphStats"] = stats_block(x["graph"]["stats"])

    out["howSteps"] = "\n        ".join(
        f'<div class="step rise"><div class="n">{esc(s["n"])}</div>'
        f'<h4>{esc(s["h4"])}</h4><p>{esc(s["p"])}</p></div>'
        for s in x["how"]["steps"]
    )

    for key, name in (("library", "libraryFeats"), ("graph", "graphFeats")):
        out[name] = "\n        ".join(
            f'<div class="rise"{stag(n)}><h4>{esc(f["h4"])}</h4><p>{esc(f["p"])}</p></div>'
            for n, f in enumerate(x[key]["feats"])
        )

    out["useItems"] = "\n        ".join(
        f'<div class="use rise"{stag(n)}><h4>{I[ic]}{esc(i["h4"])}</h4>'
        f'<div class="blk pain"><span class="lbl">{esc(i["painLabel"])}</span><p>{esc(i["pain"])}</p></div>'
        f'<div class="blk fix"><span class="lbl">{esc(i["fixLabel"])}</span><p>{esc(i["fix"])}</p></div></div>'
        for n, (i, ic) in enumerate(zip(x["uses"]["items"], ["doc", "people", "list"]))
    )
    out["usesNote"] = f'{I["alert"]}<span>{esc(x["uses"]["note"])}</span>'

    fmt_icons = ["doc", "image", "wave"]
    out["detailItems"] = "\n        ".join(
        f'<div class="rise"{stag(n)}><h4>{esc(i["h4"])}</h4><p>{esc(i["p"])}</p></div>'
        for n, i in enumerate(x["details"]["items"])
    )

    out["formatItems"] = "\n        ".join(
        f'<div class="fmt-item rise"{stag(n)}><h4>{I[fmt_icons[n % len(fmt_icons)]]}{esc(g["h4"])}</h4>'
        f'<p>{esc(g["p"])}</p></div>'
        for n, g in enumerate(x["formats"]["groups"])
    )

    # 识别能力三卡：第 2 张（本地 OCR 模型）是重点，给白卡 + 边框突出
    recog = []
    recog_icons = ["scan", "spark", "mic"]
    for n, c in enumerate(x["recognize"]["cards"]):
        cls = "recog-card hi rise" if n == 1 else "recog-card rise"
        meta = f'<div class="meta">{esc(c["meta"])}</div>' if c.get("meta") else ""
        if c.get("link"):
            meta += (f'<a class="more" href="{esc(c["link"]["href"])}" target="_blank" '
                     f'rel="noopener">{esc(c["link"]["label"])} →</a>')
        recog.append(
            f'<div class="{cls}"{stag(n)}><div class="idx">{I[recog_icons[n]]}{n + 1:02d}</div>'
            # 模型名里的连字符用不换行连字符，避免英文版断成 "MiniCPM-" / "OCR"
            f'<h4>{esc(c["h4"]).replace("MiniCPM-OCR", '<span class="nb">MiniCPM-OCR</span>')}</h4>'
            f'<p>{esc(c["p"])}</p>{meta}</div>'
        )
    out["recognizeCards"] = "\n        ".join(recog)

    out["creditLinks"] = "\n        ".join(
        f'<a href="{esc(l["href"])}" target="_blank" rel="noopener">{esc(l["label"])}</a>'
        for l in x["footer"]["credits"]["links"]
    )

    os_icons = {
        "macOS": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.4 12.7c0-2.2 1.8-3.3 1.9-3.4-1-1.5-2.6-1.7-3.2-1.7-1.4-.1-2.7.8-3.4.8-.7 0-1.8-.8-3-.8-1.5 0-2.9.9-3.7 2.2-1.6 2.7-.4 6.7 1.1 8.9.7 1.1 1.6 2.3 2.8 2.2 1.1 0 1.5-.7 2.9-.7 1.3 0 1.7.7 2.9.7 1.2 0 2-1.1 2.8-2.2.9-1.3 1.2-2.5 1.3-2.6-.1 0-2.4-.9-2.4-3.4zM14.2 5.9c.6-.8 1-1.8.9-2.9-.9 0-2 .6-2.7 1.4-.6.7-1.1 1.8-1 2.8 1 .1 2.1-.5 2.8-1.3z"/></svg>',
        "Windows": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M3 5.6l7.4-1v7.1H3V5.6zm0 12.8l7.4 1v-7.1H3v6.1zM11.5 4.4L21 3v8.7h-9.5V4.4zm0 15.2L21 21v-8.7h-9.5v7.3z"/></svg>',
    }
    mirror_icon = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M11 3h2v8.6l3.3-3.3 1.4 1.4L12 15.4 6.3 9.7l1.4-1.4L11 11.6V3zM5 18h14v2H5z"/></svg>'

    cards = []
    for n, c in enumerate(x["download"]["cards"]):
        icon = os_icons.get(c["os"], mirror_icon)
        tag_cls = "tag" if n != 1 else "tag plain"
        if c["os"] == "macOS":
            href, dl = DOWNLOAD_URLS["mac"], ' data-dl="mac"'
        elif c["os"] == "Windows":
            href, dl = DOWNLOAD_URLS["win"], ' data-dl="win"'
        else:
            href, dl = MIRROR_URL, ' target="_blank" rel="noopener"'
        tag = f'<span class="{tag_cls}">{esc(c["tag"])}</span>' if c.get("tag") else ""
        cards.append(
            f'<div class="dl-card rise"><div class="dl-os">{icon}{esc(c["os"])}{tag}</div>'
            f'<div class="dl-meta">{c["meta"]}</div>'  # meta 含 <br>，是排版需要，不转义
            f'<a class="btn btn-primary" href="{href}"{dl}>{esc(c["btn"])}</a>'
            f'<div class="dl-alt">{esc(c["alt"])}</div></div>'
        )
    out["downloadCards"] = "\n        ".join(cards)

    out["downloadNotices"] = "\n      ".join(
        f'<div class="notice rise"><div class="k">{esc(n["k"])}</div><p>{esc(n["p"])}</p></div>'
        for n in x["download"]["notices"]
    )

    out["downloadSteps"] = "\n        ".join(
        f'<div class="step rise"><div class="n">{esc(s["n"])}</div>'
        f'<h4>{esc(s["h4"])}</h4><p>{esc(s["p"])}</p></div>'
        for s in x["download"]["steps"]
    )

    out["priceCards"] = "\n        ".join(
        f'<div class="price-card{" hi" if n == 0 else ""} rise">'
        f'<div class="dl-os" style="font-size:15px">{esc(c["name"])}</div>'
        f'<div class="amt">{esc(c["amt"])}<small>{esc(c["amtSmall"])}</small></div><ul>'
        + "".join(f"<li>{esc(i)}</li>" for i in c["items"])
        + "</ul></div>"
        for n, c in enumerate(x["price"]["cards"])
    )

    out["faqItems"] = "\n        ".join(
        f'<details class="rise"><summary>{esc(i["q"])}</summary><p>{esc(i["a"])}</p></details>'
        for i in x["faq"]["items"]
    )

    return out


# 两平台版本可以不同（Windows 1.0.0 未真机验证时留在上一版）
DOWNLOAD_URLS = {
    "mac": "https://github.com/fuyaoai/alkaid/releases/download/v1.0.0/Alkaid-1.0.0-arm64.dmg",
    "win": "https://github.com/fuyaoai/alkaid/releases/download/v0.20.31/Alkaid-0.20.31-win32-x64.zip",
}
MIRROR_URL = "https://sg4jd3qqk9.feishu.cn/wiki/TQLRwaxX1iqdqVkXZFvcN2lonLg"


def render(lang_key):
    x = json.loads((I18N / f"{lang_key}.json").read_text(encoding="utf-8"))
    t = TPL.read_text(encoding="utf-8")

    blocks = render_blocks(t, x)
    # lang.* 是模板专用的路由信息，用 t. 前缀与 i18n 的 lang 键隔开，避免扁平化时撞名
    ctx = {**x, **EXTRA[lang_key], **blocks}
    ctx["t"] = dict(x["lang"])
    # 扁平化：把嵌套 dict 展开成 "a.b.0.c" → 值
    flat = {}

    def walk(o, p=""):
        if isinstance(o, dict):
            for k, v in o.items():
                walk(v, f"{p}.{k}" if p else k)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, f"{p}.{i}")
        else:
            flat[p] = o

    walk(ctx)

    def sub(m):
        key = m.group(1)
        if key not in flat:
            raise KeyError(f"[{lang_key}] 模板里的 {{{{{key}}}}} 在 i18n/{lang_key}.json 里找不到")
        # 复合块（*Items / *Cards / metaLine / *Notices / *Points / *Steps / *Feats）
        # 是渲染器拼好的 HTML，不能再转义；其余是纯文本，必须转义防注入。
        return flat[key] if key in blocks else esc(flat[key])

    html = re.sub(r"\{\{([A-Za-z0-9_.]+)\}\}", sub, t)
    return html


def main():
    check = "--check" in sys.argv
    problems = []
    for lang_key, out_path in (("zh", HERE / "index.html"), ("en", HERE / "en" / "index.html")):
        html = render(lang_key)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(html, encoding="utf-8")
        left = re.findall(r"\{\{[^}]+\}\}", html)
        if left:
            problems.append(f"{lang_key}: 渲染后还剩占位符 {sorted(set(left))}")
        print(f"  ✓ {out_path.relative_to(HERE)}  {len(html) / 1024:.1f} KB")

    if check:
        def visible(html):
            """只看用户真能看到的文本：脚本/样式/注释/标签属性都不算。"""
            b = html.split("<body", 1)[1]
            b = re.sub(r"<script.*?</script>", " ", b, flags=re.S)
            b = re.sub(r"<style.*?</style>", " ", b, flags=re.S)
            b = re.sub(r"<!--.*?-->", " ", b, flags=re.S)
            return re.sub(r"<[^>]+>", " ", b)

        # 英文版不该出现中文正文（品牌名/微信等专名除外）
        allowed = ["摇光", "微信", "中文", "Alkaid"]
        for m in re.finditer(r"[一-鿿]{2,}", visible((HERE / "en" / "index.html").read_text(encoding="utf-8"))):
            s = m.group(0)
            if not any(a in s for a in allowed):
                problems.append(f"en: 可见正文里残留中文「{s}」")
        # 中文版不该出现整句英文（下载直链/代码/专名除外）
        for m in re.finditer(r"\b([A-Z][a-z]+(?:\s+[a-z]+){3,})\b", visible((HERE / "index.html").read_text(encoding="utf-8"))):
            problems.append(f"zh: 可见正文里残留英文句「{m.group(1)[:40]}」")
        for p in problems:
            print(f"  ✗ {p}")
        if problems:
            sys.exit(1)
        print("  ✓ 自检通过：无占位符残留、英文版无中文正文、中文版无英文句子")

    print("\n渲染完成。启动看效果：python3 -m http.server 8099  →  http://127.0.0.1:8099/")


if __name__ == "__main__":
    main()
