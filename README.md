# 中文视频工作流 2.1 · Video Studio CN

用 Codex 制作 **16:9 中文讲解视频**。从一个选题开始，先审口播稿，再看带声开场和正文样片，最后在本机导出 MP4。也可以只写稿、处理字幕，或检查已有视频。

[下载安装包](https://github.com/jinruixu/video-studio-cn/releases/download/v2.1/video-studio-cn-2.1.zip) · [中文安装说明](https://github.com/jinruixu/video-studio-cn/releases/download/v2.1/INSTALL-zh-CN.txt) · [v2.1 发布页](https://github.com/jinruixu/video-studio-cn/releases/tag/v2.1) · [SHA-256 校验](https://github.com/jinruixu/video-studio-cn/releases/download/v2.1/SHA256.txt)

## 1. 复制给 Codex 安装

先在 Codex 打开准备用来制作视频的项目。复制下面**整个代码块**发给 Codex，即可安装到当前项目。无需事先克隆仓库。

```text
请在当前项目安装中文视频工作流 Skill，版本 v2.1。

1. 从以下地址下载独立安装包到临时目录。
https://github.com/jinruixu/video-studio-cn/releases/download/v2.1/video-studio-cn-2.1.zip
2. 计算 ZIP 的 SHA-256，确认与下列值一致。若不一致，停止安装并告知我。
a862575504ac9e06e7350020df8fbb8986f128c2de5597ecf98c8cc1032c8ad7
3. 检查压缩包路径并安全解压。只把其中的 video-studio-cn 文件夹复制到当前项目的 .agents/skills/ 下。
4. 保留其他技能。如果目标目录已存在，先比较内容。相同则跳过，有差异则告知我，不直接覆盖。
5. 确认以下三个文件存在且可读取，并检查技能名称为 video-studio-cn。
.agents/skills/video-studio-cn/SKILL.md
.agents/skills/video-studio-cn/scripts/new_project.py
.agents/skills/video-studio-cn/assets/project/index.html
6. 报告安装位置及验证结果。此步骤不安装系统软件、不调用付费服务、不渲染视频。
```

<details>
<summary>不能联网下载？手动安装或使用本地 ZIP</summary>

下载上方的 **video-studio-cn-2.1.zip**。GitHub 自动生成的 Source code 压缩包包含整个仓库，层级不同。手动安装时解压独立安装包，将含有 `SKILL.md` 的文件夹放到下列位置。

```text
你的项目/
└── .agents/
    └── skills/
        └── video-studio-cn/
            ├── SKILL.md
            ├── agents/
            ├── assets/
            └── scripts/
```

如果已经克隆仓库，直接复制 [video-studio-cn 目录](./video-studio-cn/) 即可。也可以把下载好的 ZIP 放到项目根目录，再发送下面这段话。

```text
请使用当前目录的 video-studio-cn-2.1.zip 安装 Skill。
核对压缩包 SHA-256 为 a862575504ac9e06e7350020df8fbb8986f128c2de5597ecf98c8cc1032c8ad7 后，
安全解压到临时目录，把 video-studio-cn 复制到 .agents/skills/。
保留已有技能，遇到同名目录不要覆盖。验证入口和初始化脚本，报告结果。
```
</details>

## 2. 先看 8 秒静音演示

安装后在同一项目中新建对话，发送以下指令。演示无需配音账号，也不用提供自己的素材。

```text
使用 $video-studio-cn 在新的 video-demo 目录创建内置演示。
先检查本机环境，缺少依赖时列出缺项。环境就绪后运行布局检查，
启动仅本机可访问的预览服务，把可点击的链接发给我。
不要覆盖已有工程，不调用云端服务，不渲染正式全片。
```

你会看到暖手账和浅灰蓝工作台两种画面。点击播放、拖动进度条，再点「批注」记录某一秒的修改意见。演示刻意混用两种风格，出现 `mixed video_style` 警告符合预期。正式作品每期选定一种风格。

### 需要准备什么

| 要做的事 | 所需条件 |
| --- | --- |
| 调研、写稿、改稿 | 能使用项目 Skill 的 Codex。核实时效信息还需联网搜索或你提供的可靠资料 |
| 初始化视频工程、运行检查 | Python 3.10+、Node.js 22.4+ |
| 本地预览、截帧、编码 | Chrome 或 Edge、FFmpeg 和 FFprobe，需支持 libx264 与 AAC。无可用 NVENC 时可用 CPU 编码 |
| 正式制作 | 有使用权的配音 WAV、句级 SRT、真实字级 SRT，以及本期所需图片或界面素材 |

已在 Windows 上验证。其他平台和字体环境请先跑演示。**内置字幕脚本可按分句音频时长生成句级字幕，无法直接生成真实字级时间戳。** 字级对齐需另行完成，缺失时正式导演流程会暂停。

## 3. 它能做什么

| 环节 | 主要功能 | 你会收到 |
| --- | --- | --- |
| 选题与文案 | 梳理受众、核对资料和日期、检查口语表达 | 调研底稿、结构稿和可配音的纯净逐字稿 |
| 配音与字幕 | 导入授权配音，或按需连接 Fish Audio。分句、测时、检查缺失片段 | 配音、SRT 字幕和时长清单 |
| 分镜与动画 | 六类材质组件、16 种基础动作，支持手绘标记、拉帘对比、聚光和推镜 | 三版开场、导演总纲和分段工程 |
| 预览与审核 | 时间点批注、布局检查、原生 2560×1440 关键帧、拼图和独立盲审 | 按幕和秒数定位的修改意见 |
| 本地渲染 | 浏览器逐帧捕获，FFmpeg 合成。支持 1080p 或 1440p，最高 60 fps | H.264 / AAC 的 MP4 文件 |
| 成片与发布准备 | 扫描静止、可疑硬切和单帧闪烁，提取接点带声片段，核对封面与标题 | 复核材料、封面方案、标题、简介和话题 |

**怎么选风格？** 教程、经验分享可以用暖手账（`warm-journal`）。软件实操、界面讲解可以用浅灰蓝工作台（`apple-workbench`），建议准备清晰的真实界面截图。两种风格都能按段切换强动画、动画配短字或步骤引导。旧版便当盒、撕纸拼贴、水墨模板保留用于历史工程。

## 4. 从选题到成片

### 新建第一期

```text
使用 $video-studio-cn 新建独立工程 episode-001。
主题是「怎么把电脑里散落的照片整理好」，观众是第一次整理相册的人。
做一条约 90 秒的 16:9 横屏教程，采用浅灰蓝工作台，按步骤演示。
先给我调研依据、分段结构、纯口播稿及需要准备的截图清单。
等我确认文案后再处理配音，不上传私人照片。
```

文案确认后，准备配音和字幕。已有素材可以放到本期目录的 `assets/` 下，默认文件名为 `voice.wav`、`subtitles.srt` 和 `characters.srt`。使用云端配音时，先确认音色、上传范围和费用。配音与字幕确认后进入以下六步。

| 步骤 | Codex 执行的工作 | 需要你决定的事 |
| --- | --- | --- |
| 1. 选择开场 | 制作 3 版各 5–10 秒的带声样片和质检拼图 | 选一版并锁定 |
| 2. 规划正文 | 按信息密度、观众收获、素材和节奏比较方案 | 确认方向，生成一页导演总纲 |
| 3. 核对素材 | 检查素材是否齐全、清晰、获授权，有无重复字幕 | 补齐缺项后再制作正文 |
| 4. 试做正文 | 先做 30–40 秒代表性片段，展示文字大小、动作和节奏 | 确认这段能作为后续制作样板 |
| 5. 分段制作 | 依照样板制作其余段落，确定动画时间后混入音效 | 有修改意见时指出具体时间点 |
| 6. 审片与渲染 | 布局检查、抽帧、独立盲审、试听，再提供本地预览 | 预览满意后，明确下令渲染全片 |

例如，可以这样提出返修要求：

```text
使用 $video-studio-cn 修改 episode-001。
第 18 秒的重点标记出现得太早，请等口播说到对应词再出现。
只修改受影响的部分，若涉及已锁镜头，先告诉我。
修完后给我前后对比帧和新版预览链接，暂不渲染全片。
```

成片还需完整解码、看听和复核，之后再准备封面与发布文案。脚本不会替你判断听感和事实准确性。没有独立审片条件时，应保留待审材料。**渲染和对外发布分别授权。**

### 继续上次的工程

```text
使用 $video-studio-cn 继续 episode-001。读取 PROJECT_STATE.md，
运行 python -X utf8 review.py status，列出已锁镜头、失效证据和下一步。
从未通过的阶段继续，保留现有文件，不重新初始化。
```

每期有独立目录。分镜和输入路径在 `episode.json`，导演决策在 `PROJECT_STATE.md`，五阶段审核记录在 `review-state.json`。修改已审核的文件可能使后续审核失效，需重新核验。

## 5. 常见问题

**找不到 Skill？** 检查是否多套了一层同名目录。入口应为 `.agents/skills/video-studio-cn/SKILL.md`。重新打开目标项目并新建对话。

**为什么新工程提示缺少音频或场景？** 正式工程初始为空，需要补齐配音和分镜。只想验证安装时请创建带 `--demo` 的独立演示。

**能做 15 秒短视频或竖屏吗？** 当前正式流程需要开场和 30–40 秒正文样板，适合更长的横屏讲解片。短内容可以单独做文案或样片。竖屏字幕断句选项不会改变渲染画幅。

**没有 Fish Audio 或 Ditto 能用吗？** 可以先用静音演示，正式制作时导入自己的授权配音。仓库不包含付费账号、数字人模型或平台自动发布接口。

<details>
<summary>手动检查环境和运行演示</summary>

在安装了 Skill 的目标项目根目录逐行运行。若 `video-demo` 已存在，请换一个新目录名。非默认安装的浏览器可通过环境变量 `VIDEO_BROWSER` 指定程序路径。

```shell
python -X utf8 .agents/skills/video-studio-cn/scripts/new_project.py video-demo --demo
cd video-demo
python -X utf8 doctor.py
python -X utf8 check.py --dom
python -m http.server 8765 --bind 127.0.0.1
```

在本机打开 [预览工作台](http://127.0.0.1:8765/index.html?preview=1&v=1)。结束时在终端按 Ctrl+C。只在演示目录或当期工程内启动服务。
</details>

## 进一步阅读

[Skill 入口](./video-studio-cn/SKILL.md) · [期次操作手册](./video-studio-cn/assets/project/README.md) · [动作清单](./video-studio-cn/assets/project/skills/video-generator/references/actions.md) · [审核标准](./video-studio-cn/assets/project/skills/media-review/references/checklist.md)

本项目基于《自媒体 AI 视频工作流-Skill 分享包》整理。使用或再分发前，请核对原工作流及所用字体、音色、图片和视频的授权范围。
