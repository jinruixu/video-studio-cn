# 中文视频工作流 2.1

面向 Codex 的中文横屏讲解视频 Skill。支持口播稿、配音与字幕处理、动画、浏览器预览、分阶段审核、本地 MP4 渲染和封面准备。

## 安装

下载 [独立安装包](./video-studio-cn-2.1.zip)，解压后将整个 `video-studio-cn` 目录复制到目标项目的 `.agents/skills/`。确保入口为 `.agents/skills/video-studio-cn/SKILL.md`，然后新建对话。

也可以从本仓库直接复制 [Skill 源码目录](./video-studio-cn)。[安装说明](./安装与使用说明.txt) · [SHA-256 校验](./SHA256.txt)

## 第一次体验

> 使用 $video-studio-cn 在新目录中创建静音演示，检查环境并启动本地预览。

8 秒演示展示暖手账和浅灰蓝工作台。渲染需 Python 3.10+、Node.js 22.4+、FFmpeg、FFprobe 和 Chrome 或 Edge。已在 Windows 验证。

## 制作新视频

> 使用 $video-studio-cn 新建一期 90 秒横屏讲解视频，主题是如何整理电脑里的照片。先给我调研结果和口播稿。

正式制作需要授权配音及真实时间戳。句级工具不提供字级对齐。账号、付费服务、数字人模型和商用素材不随包提供。渲染与发布分别确认。基于《自媒体 AI 视频工作流-Skill 分享包》整理，使用和再分发前请核对相关授权。
