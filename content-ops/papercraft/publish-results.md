# papercraft 三端发布结果（2026-12-11）

## 网站 / Hugo（直接发布）
- 正式文章：content/articles/2026/12/11/papercraft.md（slug: papercraft，日期改 14:35 避免未来时间）
- 线上 URL：https://jackssybin.cn/articles/2026/12/11/papercraft/ （HTTP 200，已进 sitemap）
- 图片：static/images/papercraft/ 下 6 张原理图 + cases/ 3 张案例图 + cover-zhihu.png，线上全部 200
- 提交：fc34308（含 content 文章 + static/images + content-ops/website.md），CI 自动部署
- 本机 Hugo 0.147.9 有预存模板报错（render-image.html 的 hugo.Data，6 月旧文触发），与本文无关；CI hugo latest 构建成功

## 微信公众号（仅草稿，未群发）
- 草稿 media_id：snS2bupQYF7HgHImnpl8sZ6ESL3cmY019k056r0q4rF1JhvQkQ7gTUQ0nyAn2eA3
- 标题：papercraft 别再生成贴图了，用纯代码折出会动的立体绘本
- 主题：lapis（内置，青金石蓝）；正文 9 图（6 浅色原理 + 3 官方案例），封面用个人 IP 双翼版式 cover-ip.jpg（1280×544，verify_wings rc=0，vision 双图复检通过；自动随机选中 c1=cream-grad/疲惫）
- digest：94 字独立摘要，content_source_url 已设为 GitHub 地址（阅读原文），wechat-set-digest.py 回读确认
- 尾部：jk 自述引流 + 在看星标 + 5 篇真实相关阅读 + GitHub 纯文本链接
- 校验：validate-payload 0 告警；正文无外链超链接（仅 mp 内链 + GitHub 纯文本），规避 45166
- 上传文件：wechat-upload.md（绝对路径），combo-history 已追加

## 知乎专栏（仅草稿，未公开发布）
- 正式草稿 id：2114733107916166043
- 编辑 URL：https://zhuanlan.zhihu.com/p/2114733107916166043/edit
- 模式：column，compact HTML（zhihu-compact.html，5400 字符，9 图全部 zhimg CDN、content_image、零违规间距、零本地路径、零 table）
- 9 图先经 markdown 模式上传拿 CDN，再 --html-file 建正式草稿；payload 核对 9 张 zhimg 全部嵌入
- cookie：/root/.hermes/secrets/zhihu_cookie.txt 当前有效（/api/v4/me 返回 jackssybin，HTTP 200），更新了"已过期"的旧判断
- 文末话题标签：#人工智能 #AI编程 #开源项目 #程序化生成 #GitHub

## 待人工处理
- 知乎临时草稿（图片上传那一步产生的同标题重复稿）id：2114732834812343873，脚本无删除能力，需在知乎后台手动删除，避免草稿箱出现同标题重复
- 微信草稿、知乎草稿均为草稿态，公开推送/发布需用户在各自后台确认

## 验证命令
- node validate-payload.mjs wechat-upload.md --history → 0 告警
- verify_wings.py rc=0；vision 复检封面主图+cropcheck
- 线上图片逐张 curl 200；知乎 payload 9×zhimg；微信 set-digest 回读
