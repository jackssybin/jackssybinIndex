# givemotion 三端发布结果（2026-12-22）

项目：https://github.com/givemotion/givemotion ｜ 全新项目，无历史稿
slug：givemotion ｜ 网站仓库 /root/jackssybinIndex

## 仓库事实
- GitHub API 598 star / 74 fork / 3 open issues；MIT；JavaScript；created 2026-10-27；pushed_at 2026-12-17
- package/Skill v0.1.9；HEAD d7847c8（2026-12-17 merge PR#7）；Node>=20、ffmpeg、Chrome；零运行时 npm 依赖（官方声明）
- HTML/CSS/JS 合成，虚拟时钟、gm.timeline、check/snapshot/review、分段缓存、--props 数据绑定

## 实测证据（详见 verification-evidence.txt）
- Node22.22/ffmpeg7.0.2/已有 Chromium headless shell；doctor OK；init EXIT0
- starter inspect 1920x1080/30fps/10s/300f；check 0 errors/0 warnings/1 style note
- 首次 render --scale.5 --workers1 --muted：960x540/300f/10.000s/633436 bytes，9.2s，非1080p跑分
- 缓存：全局 --accent 修改→shared styles changed/300f/8.2s；同文件重跑→10/10复用/0f/0.4s；只改第一场景副标题→5/10复用/150f/4.0s
- 顺序说明：首次9.2s→全局色8.2s→同文件0.4s→第一场景文案4.0s；非严格benchmark，不能外推所有修改
- personalized --props 林夏/Pro 单帧正常；2.5s 天数29是count动画中，不是绑定错
- 自制中文5s片头：0 errors/1结尾节奏warning；150f/960x540 MP4成功，3.6s静帧vision通过；无音轨
- tsc EXIT0；unit 30/30；未跑完整 e2e/features
- 未验证：1080p/4K、多worker一致性、GPU、透明通道、音频/TTS/字幕、WebGL、review/analyze、MCP、OS、自主Agent成片、Remotion同机对比

## 标题优化（用户反馈近期标题阅读低）
- 最终微信/网站标题：**改一句视频文案只重渲150帧，givemotion把剪辑变成改代码**（27 display，quantify，0告警）
- 采用具体麻烦+实测收益，项目名后置；不再以“模型/证据链”等抽象概念为主
- 已把规则写入技能 references/content-standards.md §3.0；无打开率数据，不承诺新标题必然提升阅读
- 近期备选：
  - Visualize：《AI做的图只能看？Visualize让你改参数、查来源》
  - lemo-animi：《一句话做黏土动画？lemo-animi的安装坑和实测边界》
  - Token Monitor：《几个AI工具一起烧Token？我用一份假账单查清了》

## 网站（已上线）
- URL：https://jackssybin.cn/articles/2026/12/22/givemotion/ →200
- 约2674中文字、6图 + MP4下载；所有图片200；MP4 200 video/mp4 length199871
- Hugo0.172.3本地 EXIT0/0 ERROR，文章HTML存在；sync-site 354 articles/694 entries
- 提交 5bec401 初稿；fd1a408 补中文封面；文章与资源可访问
- CI：5bec401 completed success；fd1a408 **failure at Deploy dist to server**（GitHub日志匿名403，未获详细原因）；记录提交0c58f5b触发新run；文章与资源已实测200，最终CI状态未等待完成
- 第一次图片检查漏根目录 chinese-demo.png，虽打印missing但shell未set-e仍提交；已补齐。以后必须 set -e/assert（本次Python已assert）

## 微信（草稿，未群发）
- media_id：snS2bupQYF7HgHImnpl8sRJk2dPE4FYEyQWtH89lRhqTZeDZ1TwtxDtQo4-CkJ8R
- 主题 lapis；5图；上传稿2039中文字；0告警；4篇真实相关阅读（库存仅4，未凑第5）
- IP随机c1（amber/喜爱/#07C160，verify rc0，vision全图/1:1通过）
- digest87字与source_url设置并回读成功：
  givemotion实测：10秒300帧首次渲染9.2秒；改一句文案复用5/10段、重渲150帧4秒，改全局颜色则300帧全重做。附中文片头、数据绑定、安装命令与未验证边界。

## 知乎（草稿，未公开）
- 正式 id：2118768189395974059
- edit：https://zhuanlan.zhihu.com/p/2118768189395974059/edit
- 标题：如何评价 givemotion：把视频变成可缓存的 HTML 工程，局部重渲是否真的好用
- compact HTML3194 chars、4图zhimg、6 h2；payload 4 content_image、0本地路径、0违规/空段
- 独立封面 images/zhihu-cover.jpg 1600x900；column无cover参数
- 临时传图草稿待删：2118768148803482378，https://zhuanlan.zhihu.com/p/2118768148803482378

## 待用户
1. 删除知乎临时草稿 2118768148803482378，保留正式 2118768189395974059
2. 微信/知乎审阅后自行公开；如要替换近期未群发草稿标题，需指定篇目并同步封面

- 2026-12-22 标题反馈：另将 Visualize、lemo-animi 两篇未群发微信草稿改得更直接，update/readback 成功；仅微信标题，网站/知乎未改。
