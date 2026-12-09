---
title: "Handraw Studio 开源后的新工作流：个人 IP、多模型与整篇文章配图"
url: "/articles/2026/12/06/handraw-studio-open-source/"
slug: "handraw-studio-open-source"
date: 2026-12-06T00:20:00+08:00
lastmod: 2026-12-06T00:20:00+08:00
draft: true
description: "Handraw Studio 已开源。本文实测个人 IP 参考图、五个生图服务商、文章封面与正文图规划，以及可迁移的 Markdown 图文 ZIP，并说明当前限制和部署方法。"
keyPoints:
  - "个人 IP 参考图可以进入公众号封面、文章插图和小红书组图，服务端会同步替换当前角色的提示词段。"
  - "Agnes、OpenAI、Gemini、Seedream 和通义万相已接入统一的模型注册与请求层，其他四家尚未做真实密钥在线出图验证。"
  - "文章规划默认包含一张封面和多张正文图，导出时按历史记录复制图片，生成使用相对路径的 Markdown 和 ZIP。"
  - "Agnes 已完成纯本地 IP 图片生成、封面和两张正文图批量生成以及 ZIP 解压验证。"
keyFacts:
  - label: "项目状态"
    value: "GitHub 已公开，源码与 README 可匿名访问"
  - label: "模型入口"
    value: "5 个服务商，支持自定义模型 ID"
  - label: "本次实测"
    value: "1 张封面 + 2 张正文图，导出 3 张图片"
  - label: "图库校验"
    value: "372 风格 / 170 版式 / 36 配色，578 次编译无空项"
keywords: ["Handraw Studio", "handraw-style", "个人 IP", "AI 配图", "文章插图", "公众号封面", "小红书组图", "开源项目"]
categories: ["开源项目", "效率工具"]
topic: "开源实测"
topicSlug: "open-source-review"
tags: ["AI 生图", "个人 IP", "内容创作", "handraw-style", "多模型", "Markdown"]
layout: article
contentType: article
cover: "/images/handraw-studio-open-source/cover-zhihu.png"
---

图片生成到一半，真正麻烦的部分才刚开始。

公众号封面要单独考虑横版构图，正文图得跟段落内容对上，小红书卡片又是另一种比例。好不容易把几张图做出来，换一台电脑或把文章交给编辑，图片链接和本地文件还可能全部失联。至于系列内容里的角色，上一张图和下一张图长得不像，更是常事。

Handraw Studio 最初解决的是风格库和单张出图。现在代码已经公开到 [jackssybin/handraw-studio](https://github.com/jackssybin/handraw-studio)，新增的三件事都围绕同一条内容生产链：把个人 IP 放进去，把生图模型换成可扩展的入口，再把整篇文章的封面、插图和导出一次走完。

我用一篇关于内容创作流程的短文跑了一遍。下面记录实际可用的部分，也说明哪些能力不能当成稳定承诺。

## 先给结论：它更像内容配图流水线，而不是一个更复杂的生图输入框

如果你每周都要做公众号、小红书或教程文章，这个项目值得在自己的真实选题上试一次。它减少的是重复找风格、复制提示词、记录参数和整理图片的时间。

如果只是偶尔画一张图，直接打开现成的生图网站更轻。若你要求同一个角色在几十张图里保持完全一致，或者希望粘贴长文后自动得到可直接发布的成品，当前版本仍然需要人工检查和修图。

这次最有用的变化是导出。文章图片不再只是指向 127.0.0.1 的链接，而是和 Markdown 一起打进 ZIP。解压后，文章与 images 目录可以整体搬走。

## 个人 IP：一段角色设定，加一张真正发给模型的参考图

很多工具所谓的“角色一致性”，只是在提示词里写一句“同一个人物”。这种方式能维持大致风格，却很难稳住脸型、发型和服装。

Studio 现在把角色拆成独立资产。在“管理 IP”中可以上传 PNG、JPEG 或 WebP 参考图，也可以把当前生成结果直接存为角色。名称、外貌、眼镜、服装配色和标志特征保存在 storage/characters.json，图片放在 storage/characters。

生成时，服务端根据 characterId 找到角色资料，把一致性要求追加到提示词。若模型支持图片输入，还会读取本地参考图并按服务商格式发送。OpenAI 走 multipart 图片编辑接口，Gemini 使用 inlineData，Seedream 和 Agnes 使用各自的图片字段。

这里有一个容易漏掉的细节：如果先做了文章方案，再切换 IP，方案卡片里的旧提示词仍然可能包含上一个角色。服务端没有简单判断“提示词里是否已有 IP 段”后跳过，而是每次生成都会替换这段内容。这样文字设定和本次发送的参考图始终来自同一个角色。

![Handraw Studio 创作台中的模型与 IP 设置](/images/handraw-studio-open-source/studio.png)

我专门用一张没有公网地址的本地图片测试了 Agnes。角色通过上传 data URL 创建，不携带历史生成图的远程地址，请求仍然成功返回图片。也就是说，本地上传的 IP 参考图在当前 Agnes 接口上可以直接使用，不必先找图床。

但“能发送参考图”和“角色完全一致”是两件事。不同模型对脸部、服装和多角色场景的保持能力差别很大。我的判断是，它适合建立可复用的角色基准和提示词约束，重要封面仍应多生成几版挑选，不能把一次成功当成所有场景的稳定性保证。

## 五个模型入口：统一界面，不抹平平台差异

当前注册表包含 Agnes、OpenAI、Google Gemini、火山 Seedream 和阿里通义万相。模型 ID 可以直接修改，也可以填方舟接入点。密钥按服务商分别保存，浏览器设置和服务器环境变量都能使用。

~~~text
Agnes       agnes-image-2.1-flash
OpenAI      gpt-image-2 / gpt-image-1
Gemini      gemini-3-pro-image / gemini-3.1-flash-image / gemini-2.5-flash-image
Seedream    doubao-seedream-5-0-260128 / doubao-seedream-4-0-250828
通义万相     qwen-image-2.0-pro / wan2.7-image-pro / wan2.7-image
~~~

统一层主要处理三件事：模型与密钥路由、参考图编码、尺寸适配。比如 GPT Image 的横竖版尺寸不能直接照搬目录中的 1080×1440，Qwen Image 会按比例选择推荐尺寸，Wan 2.7 则使用星号分隔的尺寸格式。

支持参考图的范围也写进了界面提示。Qwen Image 只接收文字角色设定，Wan 2.7 可以接收图片；OpenAI 的 DALL-E 旧模型不属于 GPT Image 编辑链路。切换模型前，最好先看一眼提示，而不是默认所有接口都支持垫图。

本次只有 Agnes 配置了可用密钥并完成在线出图。另外四个服务商通过本地模拟响应检查了 endpoint、请求体、鉴权头和参考图格式，没有做真实计费生成。因此，文章可以确认“适配器代码和请求构造已验证”，不能据此声称它们已经在所有账号和模型上跑通。

## 文章规划：先决定图放在哪里，再讨论画面好不好看

单张插图生成得再漂亮，如果和前后段落没有关系，也只是一张装饰图。文章模式会先按空行和标题拆分正文，过滤过短段落，再根据篇幅选择插图数量。每个点位保留 blockIndex、章节标题、原文锚点和配图目的。

知识类文章会优先选择流程、对比、数字和结构类版式，提示词要求保留公式、阈值与关键数字。叙事类文章则更偏向场景和隐喻。这些判断来自本地关键词与段落规则，不是大模型对全文的深度理解，所以规划结果仍要检查。

封面现在是方案中的第一项，编号为 1，blockIndex 为 -1。正文图从编号 2 开始，继续携带原段落位置。封面比例可以独立选择 2.35:1、16:9、3:4 或 1:1，不必被正文的 4:3 绑住。

![文章封面和正文插图规划](/images/handraw-studio-open-source/article-plan.png)

我测试的短文返回了三个点位：一张 2.35:1 封面和两张 4:3 正文图。三个提示词都包含 IP 一致性要求。页面上的文本框可以直接改词，某张失败也只重试那一张。

批量生成时，按钮会显示“正在生成 1 / 2”这样的进度。一张图失败不会立刻中止整组，错误会留在对应卡片里。只有缺少密钥时才暂停后续请求。这个改动看似普通，实际能避免为了一张失败图重新跑完整组。

## 导出 ZIP：这次交付的是可以搬走的文章包

旧版导出 Markdown 时，图片地址类似：

~~~text
http://127.0.0.1:4173/generated/xxx.png
~~~

在本机查看没有问题，发给编辑或换到另一台电脑就会失效。新版导出接口会读取方案中的历史图片 ID，在 history.json 中确认记录，再检查本地文件是否存在。复制到导出目录后，图片按封面和序号重命名。

最终 ZIP 的结构如下：

~~~text
article.md
images/
├── 01-cover.png
├── 02-figure.png
└── 03-figure.png
~~~

Markdown 中只保留 images/01-cover.png 这类相对路径。原文自带一级标题时，顺序调整为标题、封面、正文；没有标题时，使用填写的文章标题补一个一级标题。正文图按 blockIndex 插回对应段落后。

我实际解压检查过这次导出的 ZIP。三张图片都在，article.md 与导出目录中的文件内容一致，三个图片链接全部是相对路径，没有 127.0.0.1。缺图点位会跳过并计入 missing，不会生成一个看似完整、实际裂图的包。

![文章段落对应的实际插图](/images/handraw-studio-open-source/article-growth.png)

![信息图版式生成的流程示意图](/images/handraw-studio-open-source/infographic-flow.png)

这里的工程取舍很明确：导出以本机历史记录为准，不信任浏览器传来的任意文件路径。它也意味着已经从历史中删除的图片无法重新打包。重要项目在清理作品历史前，应先导出图文包或单独备份 storage/images。

## 最小运行路径：先准备风格库，再准备密钥

项目没有第三方 npm 运行依赖，但它需要读取同级的 handraw-style。最省事的目录结构是：

~~~text
projects/
├── handraw-style/
└── handraw-studio/
~~~

克隆和启动命令：

~~~bash
git clone https://github.com/yang0/handraw-style.git
git clone https://github.com/jackssybin/handraw-studio.git
cd handraw-studio
cp .env.example .env
npm start
~~~

Windows PowerShell 复制 .env 时使用 Copy-Item .env.example .env。然后在 .env 中填写至少一个服务商密钥。若风格库不在同级目录，修改 HANDRAW_ROOT 指向实际路径。

浏览器打开 http://127.0.0.1:4173 。没有密钥时仍可浏览风格库、编辑提示词和规划文章，生成请求会在鉴权阶段停下。第一次测试建议使用自己的几百字文章，先生成一张封面和一张正文图，确认风格、文字和角色后再批量跑。

## 校验结果与适用边界

发布前重新执行了两项检查：

~~~text
npm run check
npm run validate:catalog
~~~

语法检查全部通过。样式库返回 372 个风格、170 个版式、36 个配色和 578 个编译组合，missingImages 与 emptyPrompts 都是空数组。这能证明当前本地样式数据完整，不能证明模型会忠实执行每一条排版要求。

本次文章测试中，Agnes 封面接口请求约 16.7 秒，两张正文图分别约 15 秒和 16 秒；通过页面重新生成封面约 20.7 秒，批量生成剩余两张约 30.5 秒。样本很少，网络、提示词长度和服务负载都会影响结果，不能当成固定性能指标。

适合使用的人：

- 持续更新公众号、知乎、小红书或教程文章，希望统一视觉参数的创作者。
- 需要按文章段落安排信息图、流程图和氛围插图的作者。
- 想把个人 IP 参考图纳入日常配图流程，并保留完整生成记录的人。
- 愿意在本地管理 API 密钥、图片和文章包的人。

建议先等等的人：

- 期望严格锁定同一张脸、同一套服装，且不愿逐张筛选的人。
- 需要大模型深度理解长文、自动改写并保证事实和数字无误的人。
- 需要云端账号、多人协作、权限管理或一键发布到平台的人。
- 准备把服务直接暴露到公网，却没有额外增加认证和访问限制的人。

网站默认只监听 127.0.0.1。把 HOST 改成 0.0.0.0 后，同一局域网的其他设备可能使用你的服务器密钥和历史图片。公网部署应放在带 HTTPS、身份认证和速率限制的反向代理后面。

这次开源版本把“单张出图工具”向“个人内容视觉资产工作台”推进了一步。角色、模型和文章包都有了实际入口，但文章理解、角色稳定性和平台发布仍有明显的人工环节。先把它当成一个可检查、可修改、可备份的本地生产工具，会比期待一键得到发布级成品更合适。

项目地址：[github.com/jackssybin/handraw-studio](https://github.com/jackssybin/handraw-studio)  
上游风格库：[yang0/handraw-style](https://github.com/yang0/handraw-style)  
上一篇实测：[从风格库到出图：Handraw Studio 的五类内容配图实测](/articles/2026/12/05/handraw-studio/)
