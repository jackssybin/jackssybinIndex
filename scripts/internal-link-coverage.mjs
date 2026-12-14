// 阶段 2 正文内链覆盖率统计（只读）。
// 模板自带两类非作者内链：.Related 生成的 section.related-posts、以及老教程页
// 在正文 main 之外的「最新文章/教程目录」公共模块。本脚本只截取文章正文所在的
// <main class=post post--detail>（带标签深度计数找其闭合），再剔除其中 related-posts，
// 并排除自链，得到作者写进正文的 /articles/ 内链真实密度。
//
// 用法：node scripts/internal-link-coverage.mjs --build <hugo-build-dir>

import { readFileSync, existsSync, readdirSync } from 'node:fs'
import path from 'node:path'

const argv = process.argv
const idx = argv.indexOf('--build')
const BUILD = idx >= 0 ? argv[idx + 1] : null
if (!BUILD || !existsSync(BUILD)) { console.error('需要 --build 指向 Hugo 构建目录'); process.exit(2) }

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

// 截取文章正文容器：统一锚点是带 post--detail 的元素（老布局为 <main><article class="post post--detail">，
// 新布局为 <main class="post post--detail">）。按同名开/闭标签做深度计数，取其内部 HTML。
function articleBody(html) {
  const anchor = html.search(/<(main|article)[^>]*post post--detail[^>]*>/)
  if (anchor < 0) return ''
  const tagMatch = html.slice(anchor).match(/^<(main|article)\b/)
  const tag = tagMatch ? tagMatch[1] : 'main'
  const openEnd = html.indexOf('>', anchor) + 1
  let depth = 1
  const re = new RegExp(`<\\/?${tag}\\b[^>]*>`, 'g')
  re.lastIndex = openEnd
  let match
  while ((match = re.exec(html))) {
    if (match[0].startsWith('</')) depth -= 1
    else depth += 1
    if (depth === 0) return html.slice(openEnd, match.index)
  }
  return html.slice(openEnd)
}

const pages = listFiles(path.join(BUILD, 'articles')).filter((f) => f.endsWith('.html') && !f.endsWith(path.join('articles', 'index.html')))
const linkPattern = /href=\"?(\/articles\/[^ >\"]+)/g
let withTwo = 0
let withAny = 0
let totalLinks = 0
const histogram = {}
const zeroSamples = []
for (const file of pages) {
  const rel = path.relative(BUILD, file).split(path.sep).join('/')
  let region = articleBody(readFileSync(file, 'utf8'))
  const related = region.indexOf('<section class=related-posts>')
  if (related >= 0) region = region.slice(0, related)
  const noExt = rel.replace(/\.html$/, '')
  const self = new Set([
    `/${rel}`, `/${noExt}/`, `/${noExt}.html`,
    `/${noExt.replace(/\/index$/, '')}.html`
  ])
  const links = new Set()
  for (const m of region.matchAll(linkPattern)) {
    if (!self.has(m[1])) links.add(m[1])
  }
  const count = links.size
  histogram[count] = (histogram[count] || 0) + 1
  if (count >= 1) withAny += 1
  if (count >= 2) withTwo += 1
  if (count === 0 && zeroSamples.length < 8) zeroSamples.push(rel)
  totalLinks += count
}
const pct = (n) => `${((100 * n) / pages.length).toFixed(1)}%`
console.log(JSON.stringify({
  scope: 'author links inside article post--detail main, excluding related-posts and self',
  articlePages: pages.length,
  pagesWithAnyBodyInternalLink: withAny,
  pagesWithAtLeastTwoBodyInternalLinks: withTwo,
  coverageAtLeastTwo: pct(withTwo),
  totalBodyInternalLinks: totalLinks,
  bodyLinksPerPage: (totalLinks / pages.length).toFixed(2),
  histogram,
  zeroLinkSamples: zeroSamples
}, null, 2))
