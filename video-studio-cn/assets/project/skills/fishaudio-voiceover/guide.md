# Fish Audio 配音与字幕

用户需要先在自己的 Agent 客户端连接 Fish Audio MCP 并自行登录。官方 MCP 地址为 `https://api.fish.audio/mcp`，连接方法参见 [Fish Audio MCP 官方页面](https://fish.audio/mcp/)；浏览器登录时选择自己的团队。检查本会话实际提供的工具、参数与价格；连接步骤以服务当前官方说明为准。本包不包含账号、凭证、个人音色 ID 或克隆音频。用户可选择有使用权的音色，克隆他人音色先确认授权；请用户确认向 Fish Audio 发送的稿件，若含未公开或敏感内容，不得擅自上传。

正式逐句合成前，在项目根目录运行 `python -X utf8 review.py verify --through script`，并对用户确认的定稿先按标点及语义断句：`python -X utf8 skills/fishaudio-voiceover/scripts/subtitle_rules.py --input <稿件> --output <segments.json>`；仅用户明确要求竖屏时加 `--profile vertical`。按当前接口的文本长度限制分段；优先调用计费预估，说明音色、全文费用与余额，经用户确认后才逐段合成。超时或断连时先查历史或任务状态，避免重复付费；如果工具没有预估、历史查询或必要接口，说明实际限制并停止相关操作。

保存生成的单句音频，使用 `verify_audio.py --help` 查看当前参数，按真实片段时长拼接并生成 SRT；试听并核对文本、时长、遗漏与读音，报告费用。每条片段边界只能证明句级对齐，不能冒充词级时间戳。若视频要求词级精度，另外运行可靠对齐并校验；没有词级结果时禁止逐词精确踩点的宣称。
