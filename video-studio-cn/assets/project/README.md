# 中文视频工作流 2.1 · 期次操作
本目录是独立工作副本。所有命令在本目录运行。先执行 python -X utf8 doctor.py 。若浏览器不在默认位置，设置 VIDEO_BROWSER 指向本机浏览器程序。
运行 python -m http.server 8765 --bind 127.0.0.1 后，浏览器打开 http://127.0.0.1:8765/index.html?preview=1&v=1 。结束按 Ctrl+C。不要在含隐私文件的上级目录启动服务。
## 制作一期

1. 每期用初始化脚本单独建目录。补全 episode.json 中的时长、分段、场景和输入路径，保留 workflowVersion。新期只锁一轨，区分 roll、mode、style。按使用者提供的规则写稿，执行原 script、voice 审核。定稿 WAV、句级字幕、真实逐字 char_srt 分开存放。字级文件一条一个字符，原字幕脚本只产生句级结果，需另行对齐并核实。
2. 按 skills/video-workflow-controller/guide.md 依次办理六步。每一步使用 `python -X utf8 workflow.py --step N --report reports/stepN.md`，N 依次1至6，报告独立结论行 RESULT: PASS，第6步由盲审签 VERDICT: PASS。真实检查后再登记，补充证据用重复的 --evidence 相对路径。第1、2、4步必须在明确拍板后加 --user-approved。首次确认后不得换轨或改锁幕。
3. 第1步之前在 hook-demos/H01、H02、H03 各建 episode.json，资源路径相对工程根，每幕唯一 id，正文保留所选原幕。逐个运行 `node render.mjs --hook H01` 与 `python -X utf8 check.py --dom --episode hook-demos/H01/episode.json`，在 ?hook=H01&preview=1 查看。Step 1 增加 --hook H01（实际所选 ID）。第2步写导演总纲.md 和 segments 数组，第3步准备 assets.json 数组，每项含 file、review 及证据。第4步重复 --lock 幕ID 指定30–40秒活母本。第5步准备 briefs/D01.md 等开工单，定稿后用 `python mix.py plan.json mix.wav`，计划格式为 {"voice":"voice.wav","effects":[{"file":"effect.wav","ms":700,"gain":0.2}]}。混音可用 episode.json 的 mix 字段，保留原 audio 指针。
4. 第6步先运行 `python -X utf8 check.py --dom`，将 reports/qa 的原生帧、拼图、脚本报告交独立盲审。完整实听后交 [预览](http://127.0.0.1:8765/index.html?preview=1&v=1)，按批注修订递增 v，重新取证。独立结论不能顶替五维预览报告。执行原 video_preview 审核。变更后用 review.py status 查失效，按证据链重做。已确认的局部返修可用 workflow.py --step 5 --reopen --report reports/change.md --user-approved 撤回第5步起的导演记录，保留锁幕。各幕 data 字段见 skills/video-generator/references/actions.md。
5. 只有用户下令渲染后运行 `node render.mjs --approved --jobs 2 --out output/final.mp4`。可选 --cpu-only、--lossless-png。无 NVIDIA 编码能力时回退 libx264。使用 `node scan_mp4.mjs output/final.mp4 --seams 8,20 --cuts 12 --reading 3:6 --out reports/scan-v1` 按实际秒数替换。扫描针对固定帧率，接点离首尾至少2秒，结果为疑点。1倍速看听、成片审核、封面确认、复盘。
 

## 审核命令
使用 python -X utf8 review.py template --stage script 取报告模板，按 skills/media-review/references/checklist.md 逐项填写。以下只演示参数，按真实文件替换路径。四次明确确认和正式渲染授权分开记录。多份证据重复 --artifact。脚本不代替人眼和试听。
```bash
python -X utf8 review.py pass --stage script --report reports/script.md --artifact script.txt --user-approved
python -X utf8 review.py pass --stage voice --report reports/voice.md --artifact voice.wav --artifact subtitles.srt --user-approved
python -X utf8 review.py pass --stage video_preview --report reports/preview.md --artifact index.html --user-approved
python -X utf8 review.py pass --stage video_final --report reports/video.md --artifact output/video.mp4
python -X utf8 review.py pass --stage cover --report reports/cover.md --artifact cover.png --user-approved
```
用 python -X utf8 review.py status 检查记录。若有变更，先返修和复核失效关卡。只有在用户明确授权后才能发布。
## 适用范围
正式流程针对含 30–40 秒正文母本的横屏讲解片，另需开场时长。短于要求的项目只做策划或单独样片，说明限制，不伪造登记。模板字段可查 demo/episode.json，演示中混轨和静音仅用于技术测试。默认工具不生成真实字级 SRT。使用前另行准备字级时间戳，禁止按字均摊。Ditto 仅有可选接入说明，外部服务和素材均需使用者自行授权。
