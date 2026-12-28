"""只读检查本地视频环境；不会安装软件、连接账号或上传文件。"""
import os
import shutil
import subprocess
import sys


def run(args):
    try:
        result = subprocess.run(args, capture_output=True, text=True, errors="replace", timeout=15)
        return result.returncode == 0, (result.stdout + result.stderr).strip()
    except (OSError, subprocess.TimeoutExpired):
        return False, ""


failed = []


def check(name, ok, detail):
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")
    if not ok:
        failed.append(name)


check("Python", sys.version_info >= (3, 10), f"{sys.version.split()[0]}（建议 3.10 或以上）")
ok, version = run(["node", "-p", "JSON.stringify({version:process.versions.node,websocket:typeof WebSocket==='function'})"])
if ok:
    import json
    try:
        info = json.loads(version)
        parts = tuple(int(x) for x in info["version"].split(".")[:2])
        ok = parts >= (22, 4) and info["websocket"]
        version = info["version"]
    except (ValueError, KeyError):
        ok = False
check("Node.js", ok, f"{version if ok else '未找到可用版本或缺少 WebSocket'}；要求 22.4 及以上")
for name in ("ffmpeg", "ffprobe"):
    ok, output = run([name, "-version"])
    check(name, ok, output.splitlines()[0] if ok and output else "不可用，请安装并加入 PATH")
ok, encoders = run(["ffmpeg", "-hide_banner", "-encoders"])
check("视频编码器 libx264", ok and "libx264" in encoders, "FFmpeg 需支持 libx264")
check("音频编码器 AAC", ok and any(" aac " in (' ' + line + ' ') for line in encoders.splitlines()), "FFmpeg 需支持 AAC")
candidates=[os.getenv('VIDEO_BROWSER','')]+[shutil.which(f) or '' for f in ('google-chrome','chromium','chromium-browser','chrome.exe','msedge.exe')]
for key,file in [('PROGRAMFILES','Google/Chrome/Application/chrome.exe'),('PROGRAMFILES(X86)','Microsoft/Edge/Application/msedge.exe'),('LOCALAPPDATA','Google/Chrome/Application/chrome.exe')]:
 if os.getenv(key):candidates.append(os.path.join(os.environ[key],file))
browser = any(os.path.isfile(p) for p in candidates)
print(f"[{'PASS' if browser else 'WARN'}] 浏览器: {'检测到默认位置的 Chrome/Edge/Chromium' if browser else '默认位置未发现；如已安装请渲染时用 --browser 指定程序路径'}")
print("[人工确认] Fish Audio MCP：请在实际使用的 Agent 客户端确认已连接且能调用；此脚本无法检查客户端连接状态。")
print("[人工确认] 联网搜索、中文字体和音色授权：请按需求检查。")
print("本地检查" + ("未通过：" + "、".join(failed) if failed else "通过；仍须完成以上人工确认。"))
sys.exit(1 if failed else 0)
