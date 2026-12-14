// 阶段 2 内链集群推荐器（只读，默认不改正文）。
//
// 背景（2026-12-14 体检）：322+ 篇文章中仅 7 篇（约 3%）含 /articles/ 内链，共 11 条，
// 主题集群与抓取深度几乎没有内链支撑。本脚本基于「真实 tag 重叠 + 标题词重叠」打分，
// 且只推荐在最新 Hugo 构建 canonical 集合内真实存在的目标，从机制上杜绝断链。
//
// 安全口径：
//   - 只读取 content/ 与 --build 指向的构建目录，不写任何源文件。
//   - 目标 URL 必须命中构建页面的 <link rel=canonical>，否则丢弃。
//   - 跳过草稿、已有人工内链的文章（人工策展优先，机器不覆盖）。
//   - tag 命中权重高于标题词；阈值 MIN_SCORE 用于过滤弱相关。
//
// 用法：
//   node scripts/internal-link-suggest.mjs --build <hugo-build-dir>
//   node scripts/internal-link-suggest.mjs --build <dir> --json out.json
//   node scripts/internal-link-suggest.mjs --build <dir> --md out.md
// 先用 `hugo --destination <dir> --minify --cleanDestinationDir` 生成最新构建再运行。

import { readFileSync, writeFileSync, readdirSync, existsSync } from 'node:fs'
import path from 'node:path'

const ROOT = process.cwd()
function arg(name) { const i = process.argv.indexOf(name); return i >= 0 ? process.argv[i + 1] : null }
const BUILD = arg('--build')
const JSON_OUT = arg('--json')
const MD_OUT = arg('--md')
const MIN_SCORE = Number(arg('--min-score') || '3')
const TOP_N = Number(arg('--top') || '6')
if (!BUILD || !existsSync(BUILD)) { console.error('需要 --build 指向最新 Hugo 构建目录'); process.exit(2) }

// 递归收集文件（不依赖 fs.stat，兼容 Windows）。
function listFiles(dir) {
  const result = []
  ;(function recurse(current) {
    for (const name of readdirSync(current)) {
      const full = path.join(current, name)
      let children = null
      try { children = readdirSync(full) } catch { children = null }
      if (children === null) result.push(full)
      else recurse(full)
    }
  })(dir)
  return result
}

// 从构建页面读取 canonical，形成权威 URL 白名单。
const canonicals = new Set()
const titleByCanonical = new Map()
for (const file of listFiles(path.join(BUILD, "articles")).filter((f) => f.endsWith(".html"))) {
  const html = readFileSync(file, "utf8")
  const link = html.match(/<link[^>]*rel=canonical\s+href=([^ >]+)/i)
  if (!link) continue
  canonicals.add(link[1])
  const title = html.match(/<title>(.*?)<\/title>/)
  if (title) titleByCanonical.set(link[1], title[1].replace(/\s*[-|].*$/, "").trim())
}

function parseFrontMatter(text) {
  const m = text.match(/^---\r?\n([\s\S]*?)\r?\n---/)
  if (!m) return null
  const meta = {}
  for (const line of m[1].split(/\r?\n/)) {
    let mm
    if ((mm = line.match(/^title:\s*"?(.*?)"?\s*$/))) meta.title = mm[1]
    else if ((mm = line.match(/^url:\s*"?([^"\n]+?)"?\s*$/))) meta.url = mm[1]
    else if ((mm = line.match(/^slug:\s*"?([^"\n]+?)"?\s*$/))) meta.slug = mm[1]
    else if ((mm = line.match(/^date:\s*(\d{4}-\d{2}-\d{2})/))) meta.date = mm[1]
    else if ((mm = line.match(/^tags:\s*\[(.*)\]/))) meta.tags = mm[1].split(",").map((x) => x.trim().replace(/^"|"$/g, "")).filter(Boolean)
    else if ((mm = line.match(/^draft:\s*(true|false)/))) meta.draft = mm[1]
  }
  return meta
}

const pages = []
for (const base of ["content/articles", "content/generated/articles"]) {
  const dir = path.join(ROOT, base)
  if (!existsSync(dir)) continue
  for (const file of listFiles(dir).filter((f) => f.endsWith(".md"))) {
    const raw = readFileSync(file, "utf8")
    const fm = parseFrontMatter(raw)
    if (!fm || !fm.title || fm.draft === "true") continue
    const rel = path.relative(dir, file).split(path.sep)
    const datePath = rel.length >= 3 ? `${rel[0]}/${rel[1]}/${rel[2]}` : null
    const stem = rel[rel.length - 1].replace(/\.md$/, "")
    let canonical = null
    if (fm.url) canonical = "https://jackssybin.cn" + (fm.url.startsWith("/") ? fm.url : "/" + fm.url)
    else if (datePath && fm.slug) canonical = `https://jackssybin.cn/articles/${datePath}/${fm.slug}/`
    else if (datePath) canonical = `https://jackssybin.cn/articles/${datePath}/${stem}/`
    const body = raw.replace(/^---[\s\S]*?---/, "")
    pages.push({ file: path.relative(ROOT, file).split(path.sep).join("/"), fm, canonical, exists: canonical ? canonicals.has(canonical) : false, bodyLinks: (body.match(/\]\(\/articles\/[^)#]+/g) || []).length })
  }
}
const live = pages.filter((p) => p.exists)

function titleTokens(text) {
  const out = new Set()
  for (const w of (text.toLowerCase().match(/[a-z0-9][a-z0-9.-]*/g) || [])) if (w.length > 1) out.add(w)
  const cjk = (text.match(/[一-鿿]+/g) || []).join("")
  for (let i = 0; i < cjk.length - 1; i++) out.add(cjk.slice(i, i + 2))
  return out
}
const tokens = new Map(live.map((p) => [p.canonical, titleTokens(p.fm.title)]))
const tags = new Map(live.map((p) => [p.canonical, new Set((p.fm.tags || []).map((t) => t.toLowerCase()))]));
function score(a, b) {
  let sharedTags = 0
  for (const t of tags.get(a.canonical)) if (tags.get(b.canonical).has(t)) sharedTags += 1
  const bTok = tokens.get(b.canonical)
  let sharedTokens = 0
  for (const t of tokens.get(a.canonical)) if (bTok.has(t)) sharedTokens += 1
  return sharedTags * 3 + sharedTokens * 0.5
}

const suggestions = {}
for (const page of live) {
  if (page.bodyLinks > 0) continue
  const ranked = []
  for (const other of live) {
    if (other.canonical === page.canonical) continue
    const value = score(page, other)
    if (value >= MIN_SCORE) ranked.push({ canonical: other.canonical, title: other.fm.title, score: value })
  }
  ranked.sort((a, b) => b.score - a.score)
  suggestions[page.canonical] = ranked.slice(0, TOP_N)
}
const entries = Object.entries(suggestions).filter(([, v]) => v.length >= 2)
const payload = { generatedAt: new Date().toISOString(), build: BUILD, minScore: MIN_SCORE, eligiblePages: entries.length, totalCanonicals: canonicals.size, suggestions: Object.fromEntries(entries) }
if (JSON_OUT) writeFileSync(JSON_OUT, JSON.stringify(payload, null, 2), "utf8")
if (MD_OUT) {
  const md = [`# 内链推荐（score>=${MIN_SCORE}，每篇最多 ${TOP_N} 条）`, "", `可推荐页面 ${entries.length} / 构建 canonical ${canonicals.size}`, ""]
  for (const [canonical, list] of entries) {
    md.push(`## ${titleByCanonical.get(canonical) || canonical}`, "", canonical, "");
    for (const item of list) md.push(`- (${item.score}) [${item.title}](${item.canonical})`)
    md.push("")
  }
  writeFileSync(MD_OUT, md.join("\n"), "utf8")
}
console.log(`canonical=${canonicals.size} livePages=${live.length} eligibleZeroLinkPages=${entries.length}`)
