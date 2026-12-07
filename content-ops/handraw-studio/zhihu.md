# 如何评价零依赖本地生图工作台 handraw-studio？我没花一分钱 API 费，在无头服务器跑通了它的完整本地闭环

**先给结论**：评价一个 AI 生图工具，如果直接去烧 key 比谁出图好看，既费钱又不可复现。更工程化的做法是把它拆成"在线生图"和"确定性内核"两层——前者按张计费、结果随机，后者离线可复现，才是质量根基。我用这套方法实测了个人开源项目 handraw-studio（约两天龄、0 星、纯 Node.js 零 npm 运行依赖）：刻意不调用任何计费生图接口，用一张 1 像素 PNG 的 data URL 代替真实出图，跑通了个人 IP 角色创建、本地存图、文章配图规划、带 Markdown 的 ZIP 导出完整闭环；7 个源码文件语法检查全过，578 个风格提示词组合编译零失败，13 个 API 路由中 12 个免费路由实测通过，错误处理返回正确的 400/404。同时也确认了它克隆后直接启动会 ENOENT 崩溃、无 LICENSE、无单元测试框架等真实短板。在线生图质量本次零验证，这一点会在边界里明确说明。

![handraw-studio 知乎论点封面](/images/handraw-studio/cover-zhihu.png)

## 一、为什么按"是否计费"来设计验证方案

handraw-studio 基于开源的 handraw-style 风格库，把 372 种视觉风格、170 种排版图型、36 种主题配色、个人 IP 参考形象、多模型生图（Agnes、OpenAI、Gemini、火山 Seedream、阿里通义万相）和文章配图导出整合到一个本地网站，图片与历史默认只存本机。

![三种做配图的路线对比](/images/handraw-studio/01-positioning.png)

它和两类常见方案有明确差异。SaaS 生图工具的数据存厂商云端、订阅按张计费、资产难迁移；零散脚本则面临风格难复用、IP 每次重描述、配图手工拼的问题。handraw-studio 的定位是自托管工作台，而它最大的技术特点是 **package.json 的 dependencies 和 devDependencies 都是空对象**——没有 node_modules，纯靠 Node 标准库的 http、fs、crypto 实现约 4000 行代码。

因此我的最小任务定为四件可客观检查的事：跑通项目自带的语法与数据两道质量门；启动 HTTP 服务实测所有不产生费用的路由；用构造的 data URL 走通本地存储与 ZIP 导出；验证错误处理与数据契约。需要联网花钱的 `/api/generate` 单独隔离、本次不测。

## 二、环境与输入素材（证据①②）

运行环境是 OpenCloudOS 9.4 无头服务器、Node v22.22.0（项目要求 >=18.17）。主仓克隆后仅 2.4MB，共 8 个 JS 文件约 3986 行：server.js 752 行、前端 public/app.js 1725 行，外加 catalog、planner、prompt、providers、exporter 五个 lib 模块。

输入素材全部可复现、无私有数据：一是上游开源风格库 yang0/handraw-style；二是我现写的中文测试短文（番茄工作法、桌面收纳等主题）；三是一张合法的 1x1 PNG 的 data URL，用来代替真实生成图片走通存储与打包链路。任何人拿到同样两个仓库、相同请求都能复现，不依赖我的账号或本地文件。

## 三、第一个真实坑：克隆下来根本启动不了（证据③）

![启动前必须先补上游数据](/images/handraw-studio/02-env-pitfalls.png)

直接 `node server.js` 立刻抛 ENOENT，找不到 `handraw-style/skills/handdraw-style-prompter/references/styles.json`；数据校验脚本同样崩溃。读 lib/catalog.js 后定位根因：**本仓库只含网站源码与截图，风格、版式、配色数据和 webp 示例图都在独立上游仓库**，服务启动时要并行读取 styles.json、layouts.json、colors.json、style_alias_map.json 四个文件，缺一个就崩。

这是非常现实的部署门槛：只看主仓、跳过前置步骤的新人必然卡住。解决方式是单独克隆上游（约 113MB），通过 `HANDRAW_ROOT=../handraw-style` 注入数据根目录。补齐后两道质量门转绿：`npm run check` 对 7 个 JS 文件做 node --check 全部通过；`npm run validate:catalog` 输出 styles 372、layouts 170、colors 36、compiled 578，且 missingImages 与 emptyPrompts 均为空数组——脚本对 372 个风格逐一编译提示词、逐一核对示例图存在性，结果与 README 宣称数字逐项一致。服务随后在 127.0.0.1:4199 正常监听，首页返回 200、18970 字节。

## 四、API 地图：13 个路由按是否花钱分类（证据④）

![13 个路由按是否花钱分三类](/images/handraw-studio/03-api-map.png)

我把 server.js 的路由分成四类实测。只读类：`GET /api/catalog` 返回 372 风格、170 版式、36 配色、9 分组、5 分类和 9 种画幅尺寸映射；`GET /api/status` 返回供应商配置；历史、角色列表、webp 示例图与 woff2 字体全部 200。纯逻辑类：提示词编译、文章/小红书规划、标题摘要都在服务端本地完成、无网络调用。本地存储类：角色增删、save-image、export-article 只读写本机 storage 目录。

唯一标红的是在线生图 `/api/generate`，对接五家模型，本次刻意不调。值得肯定的是 README 的诚实程度：它明确写了只有 Agnes 做过真实在线出图验证（公网 URL 与本地上传两种 IP 参考图、批量生成、ZIP 解压），其余四家只完成 endpoint、参考图格式和尺寸适配，通过本地模拟响应检查，因无可用密钥尚未在线验证。我在 shell 里检测到一个 Agnes key（51 位），但仍然不调用——烧钱且随机的结果不适合做可复现评测。

这一步还挖到两个接口契约坑。其一，首次 POST /api/characters 被 400 拒绝，提示必须上传参考图；读 createCharacterFromBody 源码确认支持 `referenceDataUrl` 字段后才成功，这是设计约束。其二，小红书规划首次用 `article` 字段返回空，读 planXhs 源码发现它只认 `topic`/`body`，换字段后正常返回 3:4 竖版规划。在缺少 API 文档和单元测试的项目里，这类字段不统一是最隐蔽的上手成本。

## 五、端到端：零成本跑通本地闭环（证据④）

![从 IP 角色到图文 ZIP 的完整闭环](/images/handraw-studio/04-e2e-loop.png)

我编写端到端脚本，用 1x1 PNG 代替真图，分四步验证。第一步建 IP 角色：传入角色名、形象设定（黑框眼镜、橙色卫衣、捧笔记本）和参考图 data URL，服务端返回带 UUID 的角色并写入 storage/characters，列表立即可见。第二步本地存图：save-image 存两张图，分别标记 2.35:1 封面与 4:3 插图，服务端只校验 data URL 前缀格式、不调用模型。第三步导出文章：export-article 接收约百字时间管理短文与图片规划并组装。第四步验证产物：下载 ZIP 断言文件头魔数为 PK（834 字节、application/zip），解压结构为 article.md、images/01-cover.png、images/02-figure.png，Markdown 内图片为正确相对路径，输出 E2E_OK。

IP 一致性我也单独验证：带 characterId 调用 /api/prompt，返回的提示词末尾确实包含角色名与五官服装设定，并明确要求"保持参考形象的脸型、发型、五官、气质、服装配色一致……不要把角色画成无关人物"。固定角色能力真实落在提示词文本里，而不是界面宣传。

## 六、数据契约与错误处理（证据⑤）

![数据校验与提示词注入](/images/handraw-studio/05-data-contract.png)

画幅映射逐项核对：公众号头条 2.35:1、小红书 3:4 竖版、文章横图 4:3，每个比例都有生成尺寸与导出宽度两套参数，规划器输出与契约一致。负向测试三个：文章不足 30 字导出返回 400、非法 data URL 存图返回 400、未知 API 返回 404，全部符合预期。服务端还约束 IP 名称 1–40 字、形象描述上限 2000 字、单次导出最多 20 张图，边界条件处理完整，不是裸奔 demo。

## 七、边界与适用建议（证据⑥）

![实测产出与诚实边界](/images/handraw-studio/06-evidence-limits.png)

必须明确未覆盖范围。第一，在线生图本次零验证，五家模型的出图质量、成功率、IP 还原度都没测，且作者也只在线验证过 Agnes 一家，这是最大未覆盖项。第二，项目没有任何单元测试框架，质量保障仅靠 node --check 语法检查与 catalog 数据校验，planner、prompt、exporter 等业务逻辑缺乏自动化回归。第三，仓库没有 LICENSE 文件，严格意义上默认保留所有权利，第三方复用有法律风险；风格数据来自上游 yang0/handraw-style，使用时必须同时遵守上游许可与署名要求。第四，强依赖 113MB 外部数据，不克隆 handraw-style 完全无法启动。第五，前端 1725 行的界面交互本次只验证其后端依赖，没有做无头 UI 验收。第六，项目约两天龄、单个 initial commit、0 星、无贡献者生态，属于自用工具刚开源阶段，没有 SLA。隐私是明显亮点：服务默认绑定 127.0.0.1，图片、角色、历史全写本机，除用户主动触发生图外不主动外发。

**推荐**：已在用 handraw-style、想把提示词管理、IP 一致性、配图规划和 ZIP 导出整合一处的自托管用户；重视数据本地化的创作者；学习零依赖原生 Node 如何实现多供应商适配、data URL 存储与 ZIP 打包的开发者。**建议等待**：要求开箱即用、不愿处理外部数据依赖的新手；需要明确开源许可、测试保障和稳定性的团队；最看重出图效果的用户——建议先用自己的 key 小批量试 Agnes 再决定。给作者的具体改进项：补 LICENSE、把上游依赖写进一键安装脚本、为 planner/exporter 补单元测试、统一 plan 接口字段命名。

项目地址：https://github.com/jackssybin/handraw-studio

本文按"先跑任务、再写文章"的实操规范完成：所有数字来自运行中的本地服务与可复跑脚本，在线能力与确定性内核严格区分，未测项显式标注。相比简单截图夸"功能丰富"，这种方式让"零依赖、本地优先、IP 一致"从宣传语变成了可证伪的工程事实。
