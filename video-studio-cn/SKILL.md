---
name: video-studio-cn
description: 制作中文横屏讲解视频，支持选题调研、口播稿、配音字幕、暖手账或浅灰蓝工作台动画、时间点批注、独立审片、本地 MP4 渲染及封面交付。用于启动或继续视频工作流 2.1，也可单独运行技术演示或执行某一阶段。
---

# 中文视频工作流 2.1

判断用户要体验、开新期、继续既有期次还是只做单项。仅需文案时直接按文案规范工作，不要求安装渲染环境。遵循当前项目的用户规则，未经授权不上传素材、不计费、不发布。

## 首次使用
将下文 SKILL_DIR 替换成本文件所在目录，路径带空格时加引号。命令在用户指定的工作区运行。新目录应位于 Skill 外，默认使用新的相对目录名；目标已存在时先检查其状态，不覆盖或重置它。
- 体验：运行 `python -X utf8 "SKILL_DIR/scripts/new_project.py" video-demo --demo`。进入 video-demo，运行 `python -X utf8 doctor.py` 和 `python -X utf8 check.py --dom`。两种风格混用 WARN 为演示预期。按该目录 README.md 启动本地预览，提供可点击的链接。需要验证编码时可执行 `node render.mjs --demo-test --test-seconds 1 --out tests/probe.mp4`。演示用本地静音时钟，不能用作正式审核。
- 新期：运行 `python -X utf8 "SKILL_DIR/scripts/new_project.py" episode-001`。可选 --style apple-workbench。进入新目录，阅读 README.md 和 skills/video-workflow-controller/guide.md。根据选题、受众、时长及素材准备调研和口播稿。此时还缺音频与分镜，不能将空工程当成故障。
- 续做：进入该期目录，读 PROJECT_STATE.md、README.md 和总控指南，运行 `python -X utf8 review.py status`。处理失效证据后从未通过的步骤继续。不得改动已锁幕或安装目录。

## 按需读取
下面路径相对新建的期次目录；未建期次时从本 Skill 的 assets/project/ 读取。
1. 文案和审核：skills/media-review/guide.md 与 references/checklist.md（相对该指南）。重要事实标来源和日期。文案经用户明确通过才进入配音。
2. 配音：skills/fishaudio-voiceover/guide.md。可使用已有授权配音。云端先核验接口、费用和上传范围。句级字幕工具不产生字级对齐。缺少真实字级 SRT 时说明缺口，暂停正式导演流程。
3. 视频：skills/video-generator/guide.md、其 references/build-rules.md 与 actions.md。按总控六步执行。导演阶段依次确认三版开场中的一版、导演总纲方向、30–40 秒正文母本。全期锁一轨。没有可用的独立审片人员或工具时提供待审材料并暂停登记。单独取得全片渲染指令。
4. 成片完整解码、看听和接点扫描后再按 skills/cover-packager/guide.md 制作封面及发布信息。说明输出相对路径、已核验范围和未决事项。

环境为 Python 3.10+、Node.js 22.4+、FFmpeg 与 FFprobe、Chrome 或 Edge。Windows 已测试，其他平台按实际环境核验。保留外部素材的权属说明，不含账号、音色、模型或平台发布接口。
