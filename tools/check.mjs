/**
 * Site probe: drives a real browser and asserts what a visitor actually does.
 *
 *   1. zh (`/`) and en (`/en/`) both load: zero console errors, zero 4xx/5xx
 *   2. the language switch round-trips and the document language really changes
 *   3. no horizontal overflow at 375 / 768 / 1024 / 1440
 *   4. the interactions work: download dropdown, FAQ accordion, mobile menu
 *   5. download links point at the expected release assets
 *   6. both language versions have the same number of sections
 *
 * Usage:
 *   python3 -m http.server 8099 &            # serve this repo
 *   node tools/check.mjs                     # optional: BASE=http://127.0.0.1:8099
 *
 * Playwright is resolved from $PLAYWRIGHT_MODULE or a plain `playwright` import:
 *   PLAYWRIGHT_MODULE=/path/to/playwright/index.js node tools/check.mjs
 */
const mod = process.env.PLAYWRIGHT_MODULE || "playwright";
const pw = await import(mod);
const { chromium } = pw.default?.chromium ? pw.default : pw;

const BASE = process.env.BASE || "http://127.0.0.1:8099";
const CHROME = process.env.CHROME_PATH || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const out = { ok: false, fail: [], checks: [] };
const fail = (m) => { out.fail.push(m); console.log("  ✗ " + m); };
const pass = (m) => { out.checks.push(m); console.log("  ✓ " + m); };

const b = await chromium.launch({ executablePath: CHROME, headless: true });

async function open(path, viewport) {
  const p = await b.newPage({ viewport });
  const errs = [], bad = [];
  p.on("pageerror", (e) => errs.push("pageerror: " + e.message));
  p.on("console", (m) => { if (m.type() === "error") errs.push("console: " + m.text().slice(0, 140)); });
  p.on("response", (r) => { if (r.status() >= 400) bad.push(`${r.status()} ${r.url()}`); });
  await p.goto(BASE + path, { waitUntil: "load" });
  await p.waitForTimeout(700);
  // Scroll to the bottom step by step: lazy images only load once they enter the viewport.
  await p.evaluate(async () => {
    for (let y = 0; y <= document.body.scrollHeight; y += 400) { scrollTo(0, y); await new Promise(r => setTimeout(r, 250)); }
    scrollTo(0, 0);
  });
  await p.waitForTimeout(1200);
  return { p, errs, bad };
}

for (const [name, path] of [["zh", "/"], ["en", "/en/"]]) {
  const { p, errs, bad } = await open(path, { width: 1440, height: 900 });
  const lang = await p.evaluate(() => document.documentElement.lang);
  const title = await p.title();
  const sections = await p.evaluate(() => [...document.querySelectorAll("main section[id], main .hero")].map(e => e.id || "hero"));
  // A lazy image that is off-screen may have loading !== "complete" while it is
  // already decoded, so assert "request succeeded and has dimensions" instead.
  const imgs = await p.evaluate(() => [...document.images].map(i => ({
    src: i.getAttribute("src"), ok: i.naturalWidth > 0, w: i.naturalWidth,
  })));
  const broken = imgs.filter(i => !i.ok);

  errs.length ? fail(`${name}: console errors ${JSON.stringify(errs)}`) : pass(`${name}: no console errors`);
  bad.length ? fail(`${name}: 4xx/5xx ${JSON.stringify(bad)}`) : pass(`${name}: no 4xx/5xx`);
  broken.length ? fail(`${name}: images failed to load ${JSON.stringify(broken.map(i => i.src))}`) : pass(`${name}: all ${imgs.length} images loaded`);
  pass(`${name}: lang=${lang} · title=${title.slice(0, 40)}…`);
  pass(`${name}: sections ${sections.join(" / ")}`);

  out[name + "Sections"] = sections.length;
  sections.includes("hero") ? null : fail(`${name}: hero section not found (selector main .hero)`);

  // No horizontal scroll at four breakpoints
  for (const w of [375, 768, 1024, 1440]) {
    await p.setViewportSize({ width: w, height: 900 });
    await p.waitForTimeout(250);
    const over = await p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    over > 1 ? fail(`${name}@${w}: horizontal overflow ${over}px`) : pass(`${name}@${w}: no horizontal scroll`);
  }

  // Interactions
  await p.setViewportSize({ width: 1440, height: 900 });
  await p.waitForTimeout(200);

  // Download dropdown: opens on click, closes on Escape
  await p.locator("#hero-dl").click();
  await p.waitForTimeout(250);
  const menuOpen = await p.locator("#dl-menu").isVisible();
  menuOpen ? pass(`${name}: download dropdown opens`) : fail(`${name}: download dropdown does not open`);
  await p.keyboard.press("Escape");
  await p.waitForTimeout(250);
  const menuClosed = !(await p.locator("#dl-menu").isVisible());
  menuClosed ? pass(`${name}: Escape closes the dropdown`) : fail(`${name}: Escape does not close the dropdown`);

  // Download targets. The two platforms may differ: macOS tracks the page
  // version, Windows stays on the last verified build.
  const hrefs = await p.evaluate(() => [...document.querySelectorAll("[data-dl]")].map(a => ({ k: a.dataset.dl, h: a.href })));
  const macH = hrefs.filter(x => x.k === "mac").every(x => /releases\/download\/v1\.0\.0\/Alkaid-1\.0\.0-arm64\.dmg$/.test(x.h));
  const winH = hrefs.filter(x => x.k === "win").every(x => /releases\/download\/v0\.20\.31\/Alkaid-0\.20\.31-win32-x64\.zip$/.test(x.h));
  const verOk = hrefs.length >= 2 && macH && winH;
  verOk ? pass(`${name}: download targets mac=v1.0.0 / win=v0.20.31 (${hrefs.length} links)`) : fail(`${name}: wrong download targets ${JSON.stringify(hrefs)}`);

  // FAQ accordion: open the first entry, expect its answer to show
  const first = p.locator("#faq details").first();
  await first.locator("summary").click();
  await p.waitForTimeout(250);
  const faqOpen = await first.locator("p").isVisible();
  faqOpen ? pass(`${name}: FAQ entry opens`) : fail(`${name}: FAQ entry does not open`);
  const faqCount = await p.locator("#faq details").count();
  pass(`${name}: FAQ ${faqCount} entries`);

  // Language switch is reachable
  const langHref = await p.locator("header .lang").getAttribute("href");
  const langText = (await p.locator("header .lang").innerText()).trim();
  pass(`${name}: language switch → ${langText} (${langHref})`);

  // Mobile menu
  await p.setViewportSize({ width: 375, height: 800 });
  await p.waitForTimeout(250);
  const burgerVisible = await p.locator("#burger").isVisible();
  burgerVisible ? pass(`${name}@375: burger visible`) : fail(`${name}@375: burger not visible`);
  await p.locator("#burger").click();
  await p.waitForTimeout(250);
  const mmenu = await p.locator("#mobile-menu").isVisible();
  mmenu ? pass(`${name}@375: mobile menu opens`) : fail(`${name}@375: mobile menu does not open`);

  await p.close();
}

// The language switch really switches
{
  const { p } = await open("/", { width: 1440, height: 900 });
  await p.locator("header .lang").click();
  await p.waitForLoadState("load");
  await p.waitForTimeout(500);
  const lang = await p.evaluate(() => document.documentElement.lang);
  const url = p.url();
  lang === "en" && /\/en\/$/.test(url) ? pass(`switch: zh → en ok (lang=${lang}, ${url})`) : fail(`switch failed lang=${lang} url=${url}`);
  await p.locator("header .lang").click();
  await p.waitForLoadState("load");
  await p.waitForTimeout(500);
  const lang2 = await p.evaluate(() => document.documentElement.lang);
  lang2 === "zh-CN" ? pass(`switch: en → zh ok (lang=${lang2})`) : fail(`switch back failed lang=${lang2}`);
  await p.close();
}

// Structure parity between the two versions
if (out.zhSections === out.enSections) pass(`both versions have the same section count (${out.zhSections})`);
else fail(`section count differs: zh=${out.zhSections} en=${out.enSections}`);

await b.close();
out.ok = out.fail.length === 0;
console.log(`\n${out.ok ? "✅ all passed" : "❌ " + out.fail.length + " failed"} (${out.checks.length} checks passed)`);
process.exit(out.ok ? 0 : 1);
