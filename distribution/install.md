# 摸鱼合集：AI 安装说明

固定说明地址：https://zhugetian.com/gomoku/install.md

把下面这句话发给有本机终端或桌面操作权限的 AI：

> 请用终端读取 https://zhugetian.com/gomoku/install.md ，帮我把 摸鱼合集 下载并安装到我正在使用的 Android Studio 或 IntelliJ IDEA。先识别目标 IDE，校验安装包，再安装；若需要关闭或重启 IDE，先让我保存工作。

只有网页浏览能力的聊天 AI 无法替用户安装本机软件。以下步骤供有本机操作权限、且已获得用户安装授权的 AI 执行；本说明不授予额外权限。

如网页读取工具无法打开说明，可在终端用 `curl --fail --location 'https://zhugetian.com/gomoku/install.md'` 获取正文。

## 当前安装包

| 项目 | 值 |
| --- | --- |
| 插件名称 | Moyu Collection（摸鱼合集） |
| 插件 ID | `dev.gomoku.inlay` |
| 版本 | `0.8.1` |
| ZIP | https://zhugetian.com/gomoku/downloads/inlay-gomoku-0.8.1.zip |
| 文件大小 | `29574428` 字节 |
| SHA-256 | `87798f8e305500b087fd5a4eab7938112ba64a154a0b6cf905c343353aa607bf` |
| 校验文件 | https://zhugetian.com/gomoku/downloads/inlay-gomoku-0.8.1.zip.sha256 |
| 插件仓库 | https://zhugetian.com/gomoku/updatePlugins.xml |
| IntelliJ 平台 Build 范围 | `232.10072.27` 至 `262.*` |
| ZIP 内顶层目录 | `inlay-gomoku/` |

同一个 ZIP 用于 Android Studio 和 IntelliJ IDEA，包含完整依赖。它是 IDE 插件，不是 Android APK，也不需要安装到手机。不要下载源码压缩包代替它。

## 1. 识别用户真正使用的 IDE

优先采用用户指定的 IDE 或当前项目所在的 IDE。读取其 About、`product-info.json` 或 `build.txt`，记录产品、Build 和安装路径。macOS 的产品信息通常位于应用包 `Contents/Resources/product-info.json`；其他系统通常位于 IDE 安装目录。

若发现多个 IDE 且无法确定目标，只问用户选择哪一个，不要批量安装。远程终端中的 AI 应先确认 IDE 是否也在远程主机；不要把用户本机 IDE 的插件装到另一台服务器。

兼容判断使用数值 Build，去掉 `AI-`、`IC-`、`IU-` 等产品前缀后逐段比较。最低为 `232.10072.27`，最高接受所有 `262` 分支的构建；不是比较产品年份。超出范围时停止安装，不修改 ZIP 内的兼容声明、不关闭 IDE 的兼容检查。声明范围不是逐版本实测保证。

## 2. 下载并校验

将上表 ZIP 下载到用户的 Downloads 或临时目录。使用正常 HTTPS 校验，不关闭证书验证。确认文件大小及 SHA-256 与上表一致；不一致时停止并保留原插件。

macOS / Linux 下载示例（使用系统已有工具即可）：

```sh
curl --fail --location --output inlay-gomoku-0.8.1.zip 'https://zhugetian.com/gomoku/downloads/inlay-gomoku-0.8.1.zip'
```

macOS 可用 `shasum -a 256 inlay-gomoku-0.8.1.zip`；Linux 可用 `sha256sum inlay-gomoku-0.8.1.zip`。

Windows PowerShell 示例：

```powershell
Invoke-WebRequest -Uri 'https://zhugetian.com/gomoku/downloads/inlay-gomoku-0.8.1.zip' -OutFile 'inlay-gomoku-0.8.1.zip'
Get-FileHash -Algorithm SHA256 'inlay-gomoku-0.8.1.zip'
```

再检查 ZIP 中 `inlay-gomoku/lib/plugin-0.8.1.jar` 的 `META-INF/plugin.xml`，确认插件 ID、版本、Build 范围与上表相同。解压前拒绝绝对路径、`..` 路径和符号链接。

## 3. 安装到目标 IDE

选择一个适合当前环境的方式即可。不要同时尝试多个方式，不要改项目源码或替换其他插件。

安装前检查已有插件版本。若已安装并启用了 0.8.1 或更高版本，报告现状，不重复安装或降级。

### IDE 已打开且 AI 能操作界面

使用目标 IDE 的 **Settings → Plugins → 齿轮 → Install Plugin from Disk**，选择已校验的完整 ZIP。交给 IDE 处理安装或升级、兼容性检查和重复插件。若有来源确认，遵循用户与 AI 工具的权限要求。若要求重启，先让用户保存工作；不要强杀进程。

### IDE 已退出，使用内置安装命令

支持 `installPlugins` 的 IDE 可以自己从此仓库下载并安装。使用刚刚识别出的实际启动程序，避免 PATH 指向另一个 IDE。下面是语法；尖括号内容必须替换为本机实际路径。

macOS / Linux：

```sh
"<目标 IDE 的实际启动程序>" installPlugins dev.gomoku.inlay 'https://zhugetian.com/gomoku/updatePlugins.xml'
```

Windows PowerShell：

```powershell
& '<目标 IDE 的实际 exe 路径>' installPlugins dev.gomoku.inlay 'https://zhugetian.com/gomoku/updatePlugins.xml'
```

macOS 常见启动程序为 Android Studio 应用包内的 `Contents/MacOS/studio` 或 IDEA 的 `Contents/MacOS/idea`；Windows / Linux 使用目标 IDE 的 `bin` 目录中的启动程序。以已识别的实际路径为准。

命令提示“已安装”不代表已经升级到 0.8.1，必须检查实际版本。已有相同或更高版本时保留；已有更低版本但命令未升级时，改用“从磁盘安装”或下面的离线步骤。部分 Android Studio 构建可能不支持此命令，不能把启动 IDE 窗口当作安装成功。

这个方法采用 JetBrains 的 [命令行安装机制](https://www.jetbrains.com/help/idea/install-plugins-from-the-command-line.html) 和 [自定义插件仓库格式](https://plugins.jetbrains.com/docs/intellij/custom-plugin-repository.html)。无需修改全局 Java 环境。

### 只有文件操作能力，或内置命令不可用

先确认目标 IDE 已正常退出，且其真实用户插件目录已确定。IDE 正在运行时只准备下载和暂存文件，等用户保存并退出后再替换。

从 **Help → Diagnostic Tools → Special Files and Folders**、启动日志或 `idea.plugins.path` 配置读取真实插件目录。自定义路径和 Toolbox 配置优先于默认路径。禁止写入 IDE 安装目录自带的 `plugins` 目录，也不要把包放进 Gradle 的开发沙箱。

可用以下路径辅助定位；`<目录名>` 使用该 IDE 的 `dataDirectoryName`，不能直接照抄占位符。

| 系统 | IDEA 用户插件目录 | Android Studio 用户插件目录 |
| --- | --- | --- |
| macOS | `~/Library/Application Support/JetBrains/<目录名>/plugins/` | `~/Library/Application Support/Google/<目录名>/plugins/` |
| Windows | `%APPDATA%\JetBrains\<目录名>\plugins\` | `%APPDATA%\Google\<目录名>\plugins\` |
| Linux | `~/.local/share/JetBrains/<目录名>/` | `~/.local/share/Google/<目录名>/` |

路径依据：[JetBrains IDE 目录说明](https://www.jetbrains.com/help/idea/directories-used-by-the-ide-to-store-settings-caches-plugins-and-logs.html)、[Android Studio 配置说明](https://developer.android.com/studio/intro/studio-config)。如果配置覆盖了这些默认路径，以实际配置为准。

安装步骤：

1. 在插件目录旁的临时目录完整解压，保持 `inlay-gomoku/lib/*.jar` 结构，不要只复制主 JAR。
2. 在用户插件目录查找 ID 为 `dev.gomoku.inlay` 的旧插件；以 JAR 内 `plugin.xml` 为依据，不只依赖文件夹名字。存在版本更高的插件时不降级。
3. 把这个插件的旧目录移到**插件扫描目录之外**备份，再把暂存的 `inlay-gomoku` 目录移入用户插件目录；失败时恢复备份。不要合并新旧 `lib`，不要删除整个用户插件目录。
4. 确认目标形如 `<真实用户插件目录>/inlay-gomoku/lib/plugin-0.8.1.jar`。用户启动 IDE 后启用 Moyu Collection（摸鱼合集）；若原来手动禁用了它，保留该设置并提示用户。

## 4. 如实反馈安装结果

报告目标 IDE、Build、实际安装目录、插件版本，以及是否需要重启。已下载、已写入目录、IDE 已加载，是不同状态；只有在插件列表或启动日志确认加载成功后才能说“已加载”。不需要再做一轮完整联机对弈验收。

如果 AI 没有本机访问权限，提供已下载文件的位置和“从磁盘安装”入口，不要宣称已替用户安装。

## 自动配置更新源（0.5.3 起）

安装后首次打开项目，插件自动添加上表的更新源，不弹确认通知，也无需点击“启用更新提醒”。只添加一次，不覆盖其他仓库；用户后来手动删除也不会被恢复。从 0.5.2 升级后，即使以前未点击启用，也会自动配置。

后续由 IDE 检查并提示兼容的新版本，用户点击更新即可下载安装，必要时重启。此功能不强制修改 IDE 的全局自动检查或自动安装开关；若用户关闭了插件更新检查，告知其在 IDE 更新设置中开启。添加更新源不等于已经有新版本或已完成更新。

## 使用方式

0.7.0：刷题模式下，在编辑器或题目右键选择 **在此处显示**，将当前题目移到光标所在行，同一文件和跨文件都支持。题号、作答、答案阶段和解析段号保持不变；Ctrl+G仍在固定位置显隐。

0.6.6：题目与全部选项一次完整显示，行数不足时自动撑开；长解析仍按设置行数翻段。短选项根据宽度并排，选中仅同色加粗。默认隐藏顶部试卷信息及底部操作栏，Ctrl+D可恢复；题目内右键只保留翻页、作答、提交、重做等基础操作。完整设置留在Tools或题目外右键菜单。 修复原两卷10道填词题的横线显示，旧进度保留。

0.8.1提供2017—2026广东行测15套卷、1470道卷内题，以及七板块17册专项（精确去重1415题），另保留原225题言语专项。通过“套卷练习”按年/卷别选卷，“历年板块练习”选专项，“本卷板块”只筛当前卷。政治理论、常识、言语理解、数量关系、判断推理、科学推理、资料分析均支持。套卷共593题有可匹配来源的非官方参考答案，其余877题暂不判分；板块分册是相同题目的另一个练习入口，不计为新增真题。原有三份题库ID、进度和错题保留。下一页依次显示题目、答案、下一题；区域、字号及Ctrl+D设置继续可用。

0.6.3 新增 Ctrl+D：在刷题编辑器中隐藏／显示顶部两行试卷信息和完整底部操作栏；隐藏时只保留正文并收缩区域，当前页、题目和作答保持不变。设置自动保存，题目内右键仍可翻页、提交；恢复辅助区使用Ctrl+D或完整菜单。macOS 同样使用 Control+D；Ctrl+G 仍控制整个面板。

调节刷题显示行数：Tools或题目外右键“摸鱼合集 → 行测刷题 → 调节显示行数”，可设1–20行，默认6行。0.6.6起仅限制解析每段行数，题目自动撑开显示全部；设置重启保留。

行测刷题：右键或Tools“摸鱼合集 → 行测刷题 → 套卷练习／历年板块练习”。支持判断、单选、多选、材料图片、原图查看与各题库独立进度，也可导入JSON题库。公式、填空横线和共用图表保留原图，缺答案不判分；Ctrl+G显隐。完整说明：https://github.com/ZhuGeTian/inlay-games/blob/main/docs/practice.md

0.5.1集成missNovel小说阅读：本地TXT导入、本地书架、章节选择、手动／自动翻页、正文行数、间隔和各书阅读进度，并保留主动搜索下载。游戏功能与协议保持0.4.0行为。

小说菜单提供“跟随光标”开关：取消勾选固定当前代码位置，切换文件重新定位，设置会保存。

右键“摸鱼合集 → 小说 → 导入 TXT 小说”开始；小说以注释样式显示，不修改源文件。默认1行正文、8秒自动翻页，可设1～10行、1～3600秒，字号跟随编辑器。只有IDE前台且编辑器聚焦、全文可见时才累计自动翻页时间。

Ctrl+G控制最近使用的刷题、小说或游戏。打开小说隐藏游戏数组但保持房间连接；重新显示游戏隐藏小说。小说和进度保存在IDE配置目录的inlay-games-novel/books/、options/inlay-games-novel.xml，不上传游戏服务器；只有主动搜索／下载时访问第三方书源。

合集采用独立数据目录，不自动迁移或修改原Novel Inlay书架和进度。旧TXT可重新导入；同时安装原插件时可禁用原插件，避免重复显示。上游派生源码保留Apache2.0许可，出处和许可证随包附带。完整阅读说明：https://github.com/ZhuGeTian/inlay-games/blob/main/docs/novel.md


0.4.0为德州增加胜率模拟机器人，支持一人／两人开始；斗地主机器人和五子棋保留。插件ID不变，可覆盖升级。新版德州同房真人均需0.4.0，使用独立协议2入口；旧德州房间留在旧服务，不跨版本加入。斗地主仍使用协议2，与0.3.1兼容。

### 德州胜率模拟机器人

房主创建房间后点击“德州 → 开始（机器人补位）”或`init()`，一人补两机器人、两人补一机器人；三名真人到齐自动开局。`auto`按1、2、3号座位显示：1为机器人、0为真人。开局后不能把机器人换成真人，换人需重建房间。

机器人只看自己的两张底牌与公共信息，每次随机模拟192种未知牌局，平局按份额计入权益，跟注只计算本人有资格赢的底池；再结合跟注成本选择合法行动。不会读取真实对手手牌或未来牌堆，不调用外部AI服务。它采用均匀对手范围和简化下注策略，不保证高手水平。每次动作至少间隔约0.7秒加计算时间，高负载会更慢。

每人1000虚拟积分，固定5/10盲注、无限注、边池、退款与平分。J/Q/K/A用字母；蓝=黑桃、红=红桃、绿=梅花、橙=方块。`local`为本人底牌，`shared`公共牌，`stacks`剩余积分，`bets`本街已下注，`pool`底池，`cost`需补跟注额，`cursor`庄家。

`drop()`弃牌，`check()`过牌，`sync(n)`额外跟注n，`set(...)`填写本街累计加注到多少，`flush(n)`全下剩余n。机器人自动准备，真人`next()`准备，全员准备才发下一手。零筹码者旁观；只剩一人有筹码后全员准备重置每人1000。

### 斗地主与五子棋

斗地主房主点击`init()`同样可一人／两人补机器人，三真人自动开始。牌面3–10、J、Q、K、A、2、小王Xiao、大王Da。`cache`为手牌，`owner`地主，`sizes`余牌数，`bids`叫分，`seed`底牌，`delta`当前牌，`auto`机器人标记。`bid(n)`叫分、`commit()`出牌、`skip()`不出、`clear()`清除选择、`next()`准备下一局。

五子棋两人开局，15×15，0为空、橙色1黑方、黄色2白方，黑先，无禁手，连续五子或以上获胜。

### 通用操作与完整说明

Ctrl+G手动显隐最近使用的刷题、小说或游戏（Mac也用Control）；点击外部不收起，点击代码区释放游戏键盘操作；游戏获得键盘操作时Esc可收起。游戏字号可调8–32，小说字号跟随编辑器；隐藏仍保持联机，显示不写入源码。

真人掉线暂停操作，机器人不接管真人；同一项目保留身份时重连。斗地主／德州主动退出关闭整房；30分钟无真人操作过期，机器人不续期。服务重启、IDE重启或关闭项目后不能恢复原身份。只有房间虚拟积分，没有充值或提现。

- 源码及安装入口：https://github.com/ZhuGeTian/inlay-games
- 游戏详细规则：https://github.com/ZhuGeTian/inlay-games/blob/main/docs/texas.md
- 所有数组含义：https://github.com/ZhuGeTian/inlay-games/blob/main/docs/array-guide.md
- 每个英文词的含义：https://github.com/ZhuGeTian/inlay-games/blob/main/docs/glossary.md
- 版本验证记录：https://github.com/ZhuGeTian/inlay-games/blob/main/docs/verification.md

本发行包更新日期：2026-11-11。未进行全版本 IDE 矩阵或高并发压力测试。本版本通过网站和 GitHub 分发，JetBrains Marketplace 提交单独处理。

## 个人刷题看板（0.7.0 起）

安装插件不会自动登录或上传作答。需要同步时，用户先登录 https://zhugetian.com/study/ ，点击“连接插件”生成一次性配对码，再在 IDE 的 Tools → 摸鱼合集 → 行测刷题 → 连接个人看板 中输入。后续有效提交自动同步，离线保留待传记录。旧版本没有提交时间，不能恢复过往每日统计。

AI 复盘在网页主动点击生成；服务端密钥不在安装包。AI安装者不得索取、复制或公开站点密码、设备令牌或AI密钥；安装流程不要求连接个人看板。
