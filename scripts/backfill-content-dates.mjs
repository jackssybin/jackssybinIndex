// 一次性迁移脚本：为缺日期的老教程与聚合页补 sitemap lastmod 所需的 date/lastmod。
//
// 背景（2026-12-12 体检）：public/sitemap.xml 的 435 个 <loc> 中只有 330 个带 <lastmod>。
// layouts/index.sitemap.xml 用 .Params.lastmod | default .Params.date，两者皆空就不输出 lastmod。
// 缺日期的 105 个 URL 精确对应 105 个 frontmatter 没有 date/lastmod 的内容文件：
//   - content/tutorials/{linux,mysql,netty,springboot4}/** 共 97 篇老教程
//   - content/generated 聚合页、content/_index.md 与系列 README 等固定页
//   - content/articles/2026/08/27/oh-story-*.md 这篇漏日期的正常文章
//
// 日期口径（不编造）：date=git 首次提交日期，lastmod=git 最近提交日期。
// 老教程迁入前的原始创作日期无法从本仓库取得，统一采用可证的迁入日。
// 只插入两行、不重排其它 frontmatter，保留原换行；已含 date/lastmod 的文件跳过（幂等）。
// 为避免逐文件启动 git，所有日期由一次 `git log --name-only` 批量取得。
//
// 用法：node scripts/backfill-content-dates.mjs          预演（默认不写）
//       node scripts/backfill-content-dates.mjs --apply  实际改写
// 跑完 --apply 后必须执行 Hugo 重建与 scripts/seo-check/* 回归。

import { execFileSync } from 'node:child_process'
import { readFileSync, writeFileSync, readdirSync } from 'node:fs'
import path from 'node:path'

const ROOT = process.cwd()
const APPLY = process.argv.includes('--apply')
const TUTORIALS_DIR = path.join(ROOT, 'content', 'tutorials')
const STANDALONE_FILES = [
  'content/generated/archives.md',
  'content/generated/links.md',
  'content/generated/my-github-repos.md',
  'content/generated/tutorials.md',
  'content/tutorials/linux/README.md',
  'content/tutorials/mysql/README.md',
  'content/tutorials/netty/Netty教程目录.md',
  'content/tutorials/springboot4/README.md',
  'content/articles/2026/08/27/oh-story-ai-writing-skill-for-claude-code.md',
].map((rel) => path.join(ROOT, rel))

// 常青落地页刻意不补日期：scripts/seo-check/check-build.py 明确断言
// 首页(/)、关于页(/about.html)、服务页(/services/) 不得输出 JSON-LD 日期或
// sitemap lastmod（它们没有真实发布时间，加日期属于 check-build 定义的「伪造日期」）。
// 对应源文件：content/_index.md、content/generated/about.md、content/generated/services.md。
const EXCLUDED_FILES = [
  'content/_index.md',
  'content/generated/about.md',
  'content/generated/services.md',
].map((rel) => path.join(ROOT, rel))

function listMarkdown(dir) {
  const out = []
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name)
    if (entry.isDirectory()) out.push(...listMarkdown(full))
    else if (entry.name.endsWith('.md')) out.push(full)
  }
  return out
}

function toIso(gitDate) {
  const m = gitDate.match(/^(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2}:\d{2})([+-]\d{2})(\d{2})$/)
  if (!m) throw new Error('无法解析 git 日期: ' + gitDate)
  return m[1] + 'T' + m[2] + m[3] + ':' + m[4]
}

// 一次 git log 拿到每个文件的首次与最近提交日期（按时间正序）。
function collectGitDates(targets) {
  const rels = targets.map((f) => path.relative(ROOT, f).replace(/\\/g, '/'))
  const out = execFileSync('git', ['-C', ROOT, '-c', 'core.quotepath=false', 'log', '--reverse', '--name-only',
    '--format=@@@%ad', '--date=format:%Y-%m-%dT%H:%M:%S%z', '--', ...rels],
    { encoding: 'utf8', maxBuffer: 1 << 27 })
  const first = {}
  const last = {}
  let currentDate = null
  for (const line of out.split(/\r?\n/)) {
    if (line.startsWith('@@@')) { currentDate = line.slice(3).trim(); continue }
    const name = line.trim()
    if (!name || !rels.includes(name) || !currentDate) continue
    if (!(name in first)) first[name] = currentDate
    last[name] = currentDate
  }
  return { first, last }
}

function splitFrontmatter(source) {
  const norm = source.replace(/^\uFEFF/u, '')
  if (!norm.startsWith('---')) return null
  const end = norm.indexOf('\n---', 3)
  if (end < 0) return null
  return { head: norm.slice(0, 3), fm: norm.slice(3, end), rest: norm.slice(end) }
}

const excluded = new Set(EXCLUDED_FILES)
const targets = [...new Set([...listMarkdown(TUTORIALS_DIR), ...STANDALONE_FILES])].filter((file) => !excluded.has(file))
const { first, last } = collectGitDates(targets)
const skipped = []
const backfilled = []
const errors = []

for (const file of targets) {
  const rel = path.relative(ROOT, file).replace(/\\/g, '/')
  let source
  try { source = readFileSync(file, "utf8") }
  catch (err) { errors.push(rel + ': 读取失败 ' + err.message); continue }
  const parts = splitFrontmatter(source)
  if (!parts) { errors.push(rel + ': 缺少 frontmatter'); continue }
  if (/^\s*(date|lastmod)\s*:/m.test(parts.fm)) { skipped.push(rel); continue }
  if (!first[rel] || !last[rel]) { errors.push(rel + ': git 历史为空'); continue }
  const date = toIso(first[rel])
  const lastmod = toIso(last[rel])
  backfilled.push({ rel, date, lastmod })
  if (APPLY) {
    const eol = source.includes('\r\n') ? '\r\n' : '\n'
    const inserted = eol + 'date: "' + date + '"' + eol + 'lastmod: "' + lastmod + '"'
    writeFileSync(file, parts.head + inserted + parts.fm + parts.rest, "utf8")
  }
}

console.log('模式: ' + (APPLY ? '--apply（写入）' : '预演（不写文件，加 --apply 才写入）'))
console.log('扫描目标: ' + targets.length + '，待补: ' + backfilled.length + '，已跳过: ' + skipped.length + '，错误: ' + errors.length)
for (const item of backfilled) console.log('  BACKFILL ' + item.rel + '  date=' + item.date + ' lastmod=' + item.lastmod)
for (const rel of skipped) console.log('  SKIP     ' + rel + '（已有 date/lastmod）')
for (const msg of errors) console.log('  ERROR    ' + msg)
if (errors.length) process.exitCode = 1