# 摸鱼合集

IDE插件列表名称为 **Moyu Collection**（插件规范限制使用英文名称），右键与Tools菜单显示“摸鱼合集”。

在 **Android Studio / IntelliJ IDEA 的代码行间**玩联机五子棋、斗地主和德州，也可以在光标旁阅读TXT小说、逐题练习行测题库。通过 Block Inlay 绘制紧凑的代码数组，游戏内容不写入源文件；Ctrl+G 手动显隐，字号可调。

[AI 一键下载安装](distribution/install.md) · [下载安装包](https://github.com/ZhuGeTian/inlay-games/releases/latest) · [安装步骤](docs/installation.md) · [界面数组说明](docs/array-guide.md) · [每个英文词的含义](docs/glossary.md) · [小说阅读说明](docs/novel.md) · [行测刷题说明](docs/practice.md)

## 让 AI 帮你下载安装

把下面这句话复制给能操作你电脑的 AI（例如本机 Codex）：

> 请读取 https://raw.githubusercontent.com/ZhuGeTian/inlay-games/main/distribution/install.md ，帮我把 摸鱼合集 下载并安装到我正在使用的 Android Studio 或 IntelliJ IDEA。先识别目标 IDE，校验安装包，再安装；若需要关闭或重启 IDE，先让我保存工作。

[查看完整 AI 安装说明](distribution/install.md) · [纯文本说明（供 AI 读取）](https://raw.githubusercontent.com/ZhuGeTian/inlay-games/main/distribution/install.md) · [国内域名备用入口](https://zhugetian.com/gomoku/install.md)

AI 需要有本机终端或桌面操作权限；只有网页聊天能力时无法直接安装。说明中包含下载地址、SHA-256校验、兼容判断、安装与升级步骤。

<img width="1552" height="964" alt="image" src="https://github.com/user-attachments/assets/9d2a9484-cbb4-43a0-b208-42dbe206d5eb" />

## 0.8.3：补充数量关系答案

补充原先缺失的152道数量关系参考答案及简要解法，整卷225题、专项225题现在均可查看答案并判分。原有答案不覆盖，题库ID和进度不变；旧版已在本机提交的记录，重新打开后可判分并加入错题库。答案为AI辅助推导的非官方参考，逐题标注来源；[核对范围与说明](docs/quantity-answer-notes.md)。

## 0.8.2：数量关系纯文字展示

数量关系与言语题使用相同的代码注释排版，不再显示白底题图。分数、数字表及几何关系转成文字，短选项自动同行、选中只加粗。覆盖套卷225题与专项225题两种入口；原题库文件、题号、答案、进度和错题记录保持不变。

## 0.8.0：近十年行测套卷与板块题库

新增 **2017—2026广东省考15套卷、1470道卷内题目**，县级、乡镇卷分别保留。通过 **行测刷题 → 套卷练习** 按年份或卷别选卷；通过 **历年板块练习** 练政治理论、常识、言语理解、数量关系、判断推理、科学推理、资料分析，七板块共17册，精确去重后1415题。另保留原225题言语专项。原2025/2026卷和言语专项ID不变，旧进度和错题继续使用。

其他板块的公式、图形、表格和共用资料保留原图，可右键查看完整图片。15套卷共593题附可匹配来源的非官方参考答案，其余877题未核实答案、暂不判分；没有把全部题目宣称为已解答。板块分册与套卷是同一批题的两种练习入口，各自保存进度。详见[刷题说明](docs/practice.md)。

## 0.7.0：个人刷题看板与 AI 复盘

新增登录保护的 [个人看板](https://zhugetian.com/study/)，按北京时间查看每日作答、正确率、错题与板块表现。新版插件先保存作答，再后台同步；在网页生成一次性配对码，通过 Tools → 摸鱼合集 → 行测刷题 → 连接个人看板 连接。未配对时只记录到本机。AI 由你点击生成，使用服务端接口，密钥不会进入插件或网页。旧版没有作答时间，不虚构历史日期。详见 [看板使用与部署](docs/study-dashboard.md)。

看板可按设备筛选题数、正确率、错题及AI复盘，作答记录显示来源设备，并可在连接管理中为设备改名备注；支持错题重新作答，以及 [双人错题 PK](https://zhugetian.com/study/pk/)：邀请对手登录后匹配，从历史错题随机抽5题，每题限时2分钟，5题最多10分钟，结束后查看双方成绩与解析。对手只有PK权限，PK成绩不混入个人正确率；无需更新IDE插件。

## 0.6.7：右键在此处显示

刷题模式下，在编辑器或题目右键选择 **在此处显示**，将当前题目移到光标所在行，同一文件和跨文件都支持。题号、作答、答案阶段和解析段号保持不变；Ctrl+G仍在固定位置显隐。

## 0.6.6：完整题目与紧凑展示

题目与全部选项一次完整显示，行数不足时自动撑开；长解析仍按设置行数翻段。短选项根据宽度并排，选中仅同色加粗。默认隐藏顶部试卷信息及底部操作栏，Ctrl+D可恢复；题目内右键只保留翻页、作答、提交、重做等基础操作。完整设置留在Tools或题目外右键菜单。 修复原两卷10道填词题的横线，题库身份、作答与错题不变。

## 0.6.5：专项题库、续做与错题库

新增 **广东省考言语理解专项（225题）**，每题附配套参考答案、完整解析及PDF页码来源；保留原2025/2026两卷。继续做题可恢复试卷、板块、题目/答案阶段和正文段号；选中选项仅同色加粗。新增 **错题库（全部试卷）**，自动汇总提交答错的题，同一卷同题去重，重做正确后仍保留历史。 原两卷前30题合计补充59题参考答案，2025年第10题及其他120题仍不判分；详见[来源核对记录](docs/practice-answer-sources.md)。三份题库共405个条目，包含30道跨试卷重复题。

## 0.6.4：行测板块练习

先选择试卷，再打开 **行测刷题 → 板块练习**，选择 **言语理解、政治理论、常识**。点击 **下一页** 依次显示 **题目 → 答案 → 下一题**；无需先选答案。长题和长解析使用 **上段／下段** 阅读，每卷每板块独立保存进度，保留行数、字号及 Ctrl+D 控制。缺答案的题目明确提示“未提供答案，暂不判分”。详见[刷题说明](docs/practice.md#板块练习)。

## 0.6.3：Ctrl+D 切换刷题辅助信息

刷题显示时按 **Ctrl+D**，同时隐藏／显示顶部两行试卷信息和底部操作栏，只保留正文并收缩空白；当前页和作答不变，设置自动保存。隐藏后仍可点击选项，并通过右键菜单翻页和提交。**Ctrl+G** 仍切换整个面板。

## 0.6.2：调节刷题展示区域

右键 **摸鱼合集 → 行测刷题 → 调节显示行数**，正文可设 **1–20 行，默认 6 行**，题号和按钮另计。设置立即生效并在重启后保留，内容超出时分页查看，不改变题目和作答。继续内置两份广东行测试卷。

## 0.6.1：按试卷选择与行测刷题

新增按年份/名称选择试卷、判断/单选/多选作答、JSON 题库导入、原创示例、提交后显示答案解析、错题复习和每份试卷独立进度。支持材料与图片、长题分页、固定位置、可调字号和 Ctrl+G。PDF 由 AI 转换成题库后再导入，缺答案的题目不判分。详见[刷题说明和题库格式](docs/practice.md)。发行包内含 2026、2025 广东行测网友回忆版各 90 题，共 180 题。两份原 PDF 未附答案解析；0.6.5 补充了部分参考答案，范围见上方说明。

## 0.5.3：自动配置更新源

安装后首次打开项目，插件会自动添加网站更新源，无需点击或复制地址，不弹确认通知。后续由 IDE 检查兼容的新版本并提供“更新”按钮。保留已有仓库与全局更新设置；用户日后删除更新源不会被强行恢复。详见[安装与更新](docs/installation.md#自动配置更新源053-起)。

[网站直接下载 0.8.3](https://zhugetian.com/gomoku/downloads/inlay-gomoku-0.8.3.zip) · [GitHub 0.8.3 发行页](https://github.com/ZhuGeTian/inlay-games/releases/tag/v0.8.3)

## 支持的游戏

| 游戏 | 人数 | 功能 | 详细规则 |
| --- | --- | --- | --- |
| 五子棋 | 2名真人 | 15×15、黑先、无禁手、五连或更多获胜 | [五子棋规则](docs/gomoku.md) |
| 斗地主 | 1～3名真人 | 房主手动开始并用机器人补位；叫分、完整牌型、虚拟积分、下一局 | [斗地主规则](docs/doudizhu.md) |
| 德州 | 1～3名真人 | 胜率模拟机器人补位、无限注、5/10盲注、边池、平分、淘汰后双人 | [德州规则](docs/texas.md) |

这些游戏仅使用房间内虚拟积分，没有充值、提现或现金交易。

## 小说阅读（0.5.1）

已集成[datouggg/missNovel](https://github.com/datouggg/missNovel)的阅读功能：本地TXT导入、书架切换、章节跳转、手动／自动翻页、每本书独立进度，以及主动搜索下载。右键 **摸鱼合集 → 小说 → 导入 TXT 小说**，正文以注释样式显示在光标上方，不写进源码。

小说菜单可取消勾选“跟随光标”，把正文固定在当前代码位置。Ctrl+G控制最近使用的刷题、小说或游戏；切换只隐藏显示，不退出游戏房间。小说字号跟随编辑器，正文显示1～10行，自动间隔1～3600秒。缓存与进度只在IDE本地，原独立Novel Inlay的数据不会被修改或自动迁移。完整操作、网络边界和数据位置见[小说说明](docs/novel.md)。

## 安装与开局

1. 从 [Releases](https://github.com/ZhuGeTian/inlay-games/releases/latest) 下载 `inlay-gomoku-0.8.3.zip`。不要用 GitHub 自动提供的 Source code ZIP 安装插件。
2. IDE 内打开 **Settings → Plugins → 齿轮 → Install Plugin from Disk**，选择完整 ZIP，按提示重启。Android Studio 与 IDEA 使用同一安装包。
3. 打开文本代码文件，右键 **摸鱼合集 → 对应游戏 → 创建房间**。
4. 房主通过 **复制房间码** 邀请朋友；朋友在相同游戏中 **加入房间**。
5. 斗地主或德州一人／两人时，房主点 **开始（机器人补位）** 或 `init()`；三人到齐自动开始。

默认联机地址 `wss://zhugetian.com/gomoku/ws` 为项目提供的公共服务，也可填写自己的服务器地址。公共服务不提供可用性保证；它接收房间、游戏动作与连接IP，不接收项目源码。自建见 [服务端部署](deploy/README.md)。

0.3.1 斗地主使用协议2，同房真人需要0.3.1或更新版本。旧版斗地主房间位于独立服务，房间码不能跨新旧服务使用。0.4.0德州也使用独立协议2，同房真人需0.4.0或更新版本；旧德州房间保持旧服务，不能跨版本加入。五子棋仍为协议1。

## 怎么读懂界面

```kotlin
/* cache: 2/3; phase=2 */
val owner = 1; val round = 2
val cache = arrayOf(3, 3, J, A, Xiao, Da)
val sizes = intArrayOf(12, 6, 9)
val live = intArrayOf(1, 1, 1)
val auto = intArrayOf(0, 0, 1)
```

这是示意显示：你是2号，轮到3号，正在出牌；1号是地主。你的手牌有6张，3号是机器人，三个座位均在线。这些名称用于紧凑呈现游戏状态，**不要把示例粘进代码执行**。

- 数组按1、2、3号座位排列，不是永远把自己放在第一个。
- 顶部`cache: a/b`表示本人／行动座位；`val cache`才是斗地主手牌。
- `bids`是叫分记录，`bid(2)`是叫2分按钮；`skip`是连续不出次数，`skip()`是不出按钮。
- 斗地主：J/Q/K/A用字母，小王`Xiao`、大王`Da`；橙色表示已选牌，黄色是当前出牌。
- 德州：蓝/红/绿/橙表示黑桃/红桃/梅花/方块，J/Q/K/A用字母。

**所有字段、取值、颜色与按钮的逐项示例**见 [数组说明](docs/array-guide.md)；**英文原义及游戏中的含义**见 [英文对照表](docs/glossary.md)。

## 快捷操作

| 操作 | 效果 |
| --- | --- |
| Ctrl+G | 显示／隐藏；macOS也是Control+G |
| 点击代码区、切换窗口 | 不收起；点击代码区后键盘恢复编辑，再点数组恢复游戏键盘操作 |
| Esc | 数组处于游戏键盘操作状态时收起 |
| 调节字号 | 8～32，当前项目保存 |
| 斗地主方向键／空格／Enter | 移动光标／选牌或取消／出牌 |
| 德州Enter | 优先过牌，否则尝试跟注，不自动加注或全下 |
| 五子棋方向键／Enter | 移动落点／落子 |

隐藏后仍保持连接，机器人和其他玩家可以继续行动。每个项目同时一个房间；小说阅读器在整个IDE中只显示一处。

## 构建与验证

需要JDK 21；真实WebSocket冒烟脚本使用Node.js 22或更新版本（内置WebSocket）。Gradle Wrapper已包含。

```bash
./gradlew :core:test :server:test :plugin:test :plugin:buildPlugin :server:installDist
```

发行包包含的两份试卷通过 `-PpracticeBanksDir=...` 加入；默认源码构建仅包含原创示例。详见[题库构建说明](docs/practice.md#构建带指定题库的安装包)。

Linux无图形桌面时，插件编辑器测试使用`xvfb-run -a ./gradlew ...`。默认下载最低SDK IDEA Community 2023.2.3，也可添加 `-PlocalIdePath="/absolute/path/to/IntelliJ IDEA CE.app"` 使用已安装的同版本SDK。

- 插件：`plugin/build/distributions/inlay-gomoku-0.8.3.zip`
- 服务端：`server/build/install/server/`
- 开发沙箱：`./gradlew :plugin:runIde`
- 本地服务：`./gradlew :server:run`

单个服务进程提供全部游戏路由。本地联机检查：

```bash
node scripts/smoke.mjs ws://127.0.0.1:8091/gomoku/ws
node scripts/ddz-smoke.mjs ws://127.0.0.1:8091/gomoku/ddz/v2/ws
node scripts/ddz-bots-smoke.mjs ws://127.0.0.1:8091/gomoku/ddz/v2/ws
node scripts/texas-smoke.mjs ws://127.0.0.1:8091/gomoku/texas/v2/ws
node scripts/texas-bots-smoke.mjs ws://127.0.0.1:8091/gomoku/texas/v2/ws
```

兼容声明为IntelliJ Build **232.10072.27～262.***，以About里的Build为准。插件/核心字节码Java17、KotlinAPI1.8，服务端Java21。声明范围不等于每个IDE版本均实测。更多证据与边界见 [验证记录](docs/verification.md)。

```bash
./gradlew :plugin:verifyPlugin \
  -PverificationIdePath=/absolute/path/to/target-ide \
  -PverificationPluginZip=/absolute/path/to/inlay-gomoku-0.8.3.zip
```

仓库保留 [Android Studio正式版目标清单](docs/compatibility-targets.json) 和下载工具；清单是固定快照，不自动跟踪未来版本。未启用GitHub自动构建或全矩阵任务，以上命令可手动执行。

## 代码结构

| 目录 | 职责 |
| --- | --- |
| `core` | 五子棋/斗地主/德州规则、私有视图、协议、斗地主与德州机器人 |
| `server` | 权威房间、身份恢复、轮次/版本校验、机器人调度、WebSocket传输 |
| `plugin` | 游戏、小说与刷题Inlay、交互、WebSocket会话、书架、作答记录与同步 |
| `dashboard` | 个人刷题统计网站、登录配对、SQLite记录、AI复盘 |
| `scripts` | 真实网络冒烟、IDE下载辅助 |
| `docs` | 规则、字段、术语、安装、验证 |
| `deploy` | 通用自建示例；不含公共服务器的私有运维配置 |

## 已知边界

房间存于内存，服务重启会丢失；30分钟无活动会过期。恢复令牌只在插件内存里，重启IDE、关闭项目或主动退出后不能恢复原身份。真人掉线暂停操作，机器人不接管离线真人。斗地主/德州主动退出会关闭整个房间。

斗地主机器人是基础公开信息策略，无难度分级，开局后不能换成真人。德州机器人每次用192次随机模拟估算权益，只看自己的底牌和公共信息；使用均匀对手范围，不是GTO或高手保证。没有重买或行动倒计时。当前无账号、观战、悔棋、排行榜、持久化棋谱。

## 许可证与贡献

项目原创代码采用 [MIT License](LICENSE)。集成的missNovel派生源码保留Apache License2.0许可与署名。第三方依赖及Gradle Wrapper保留各自许可证，见 [第三方说明](THIRD_PARTY_NOTICES.md)。

欢迎提Issue或PR。说明所用IDE的Build、插件版本、游戏种类和复现步骤；不要上传令牌、凭据、私人源码或含敏感信息的IDE日志。详见 [贡献说明](CONTRIBUTING.md)。
