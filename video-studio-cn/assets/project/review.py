#!/usr/bin/env python3
"""Record sequential review evidence; never substitutes for a real review."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STATE = ROOT / 'review-state.json'
STAGES = ('script', 'voice', 'video_preview', 'video_final', 'cover')
USER_APPROVAL = {'script', 'voice', 'video_preview', 'cover'}
CHECKS = {
    'script': ('audience', 'facts', 'integrity', 'originality', 'spoken'),
    'voice': ('audio', 'listening', 'subtitle', 'rights'),
    'video_preview': ('technical', 'visual', 'layout', 'sound', 'style'),
    'video_final': ('technical', 'visual', 'sound', 'consistency'),
    'cover': ('content', 'visual', 'technical', 'rights'),
}

def validate_report(text, stage):
    """Check report completeness, not the truth of its human observations."""
    if not re.search(r'^(?:RESULT|VERDICT):[ \t]*PASS[ \t]*$', text, re.MULTILINE) or re.search(r'^(?:RESULT|VERDICT):\s*(?:FAIL|PENDING)',text,re.M):
        raise ValueError('报告必须有独立一行 RESULT: PASS 或 VERDICT: PASS')
    found = {}
    for match in re.finditer(r'^- \[(PASS|FAIL|PENDING|NA)\] ([a-z_]+):\s*(.*?)\s*$', text, re.MULTILINE):
        status, key, evidence = match.groups()
        if key in found:
            raise ValueError('报告存在重复项目: ' + key)
        found[key] = (status, evidence)
    for key in CHECKS[stage]:
        if key not in found:
            raise ValueError('报告缺少审核项目: ' + key)
        status, evidence = found[key]
        if status != 'PASS' or not evidence or evidence == '填写检查方法及具体证据':
            raise ValueError('审核项目未通过或缺少证据: ' + key)
    if any(v[0] in ('FAIL', 'PENDING', 'NA') for v in found.values()):
        raise ValueError('报告存在未处理的失败或待核实项目')

def file_path(name):
    path = (ROOT / name).resolve()
    try:
        path.relative_to(ROOT)
    except ValueError:
        raise ValueError('证据必须位于项目目录内')
    if path == STATE or not path.is_file() or not path.stat().st_size:
        raise ValueError('证据不存在或为空: ' + name)
    return path

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def read_state():
    if not STATE.exists():
        return {'version': 1, 'reviews': {}}
    data = json.loads(STATE.read_text(encoding='utf-8'))
    if data.get('version') != 1 or not isinstance(data.get('reviews'), dict):
        raise ValueError('审核状态格式无效')
    return data

def statuses(data):
    result = {}
    upstream_ok = True
    for stage in STAGES:
        item = data['reviews'].get(stage)
        current = bool(item and item.get('result') == 'PASS' and (stage not in USER_APPROVAL or item.get('user_approved') is True) and isinstance(item.get('files'), dict) and item['files'])
        if current:
            for name, expected in item['files'].items():
                try:
                    if digest(file_path(name)) != expected:
                        current = False
                        break
                except (ValueError, OSError):
                    current = False
                    break
        valid = bool(upstream_ok and current)
        result[stage] = 'PASS' if valid else ('STALE' if item else 'PENDING')
        upstream_ok = valid
    if (ROOT/'PROJECT_STATE.md').exists():
        import workflow
        ledger=workflow.load()
        if ledger['qa']=='PASS' and (not workflow.fresh(ledger) or result['video_preview']=='STALE'):
            ledger['qa']='未验证'
            ledger['step']=min(ledger['step'],5)
            for key in ledger.get('steps',{}).pop('6',[]):
                ledger['evidence'].pop(key,None)
            workflow.save(ledger)
            for stage in STAGES[2:]:
                if stage in data['reviews']: result[stage]='STALE'
    return result

def main():
    p = argparse.ArgumentParser(description='审核记录：核验顺序与证据指纹，不代替看图或听审')
    sub = p.add_subparsers(dest='command', required=True)
    sub.add_parser('status')
    template = sub.add_parser('template', help='打印待填写审核报告模板，不会自动通过')
    template.add_argument('--stage', choices=STAGES, required=True)
    verify = sub.add_parser('verify')
    verify.add_argument('--through', choices=STAGES, required=True)
    record = sub.add_parser('pass', help='在真实检查通过后登记；不执行主观审核')
    record.add_argument('--stage', choices=STAGES, required=True)
    record.add_argument('--report', required=True, help='项目内检查报告，含 PASS 结论')
    record.add_argument('--artifact', action='append', required=True, help='项目内该阶段成果，可重复')
    record.add_argument('--user-approved', action='store_true', help='用户已对本阶段明确通过时才可使用')
    revoke = sub.add_parser('revoke')
    revoke.add_argument('--stage', choices=STAGES, required=True)
    args = p.parse_args()
    state = read_state()
    status = statuses(state)
    if args.command == 'template':
        print(f'# 审核报告：{args.stage}\nRESULT: PENDING\n')
        for key in CHECKS[args.stage]:
            print(f'- [PENDING] {key}: 填写检查方法及具体证据')
        print('\n问题与返工记录：\n用户确认证据：')
        return
    if args.command == 'status':
        for stage in STAGES:
            print(f'{stage}: {status[stage]}')
        return
    if args.command == 'verify':
        for stage in STAGES[:STAGES.index(args.through) + 1]:
            if status[stage] != 'PASS':
                raise ValueError(f'审核未通过或已失效: {stage} ({status[stage]})')
        print('[PASS] 审核顺序及证据指纹有效；仍需真实审查')
        return
    index = STAGES.index(args.stage)
    if args.command == 'revoke':
        for stage in STAGES[index:]:
            state['reviews'].pop(stage, None)
        STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print('[OK] 已撤销该阶段及后续审核')
        return
    for stage in STAGES[:index]:
        if status[stage] != 'PASS':
            raise ValueError(f'前置审核未通过或已失效: {stage} ({status[stage]})')
    if args.stage in USER_APPROVAL and not args.user_approved:
        raise ValueError('此阶段需要用户明确通过后才能登记 --user-approved')
    report = file_path(args.report)
    validate_report(report.read_text(encoding='utf-8'), args.stage)
    files = [report] + [file_path(x) for x in args.artifact]
    if args.stage == 'voice':
        episode = json.loads((ROOT / 'episode.json').read_text(encoding='utf-8'))
        files += [file_path(episode['audio']), file_path(episode['subtitles'])]
    if args.stage == 'video_preview':
        check = subprocess.run([sys.executable, '-X', 'utf8', str(ROOT / 'check.py')], capture_output=True, text=True, encoding='utf-8')
        if check.returncode != 0:
            raise ValueError('视频工程检查未通过: ' + check.stdout.strip())
        episode = json.loads((ROOT / 'episode.json').read_text(encoding='utf-8'))
        import workflow
        workflow.gate(episode,6)
        if (ROOT/'PROJECT_STATE.md').exists():
            files.append(file_path('PROJECT_STATE.md'))
            files.extend(file_path(n) for n in workflow.load()['evidence'])
        if episode.get('mix'):files.append(file_path(episode['mix']))
        if episode.get('events'):
            files.append(file_path(episode['events']))
            for entries in json.loads(file_path(episode['events']).read_text(encoding='utf8')).values():
                for event in entries:
                    files.extend(file_path(n) for n in event.get('frames',[]) or [event['image']])
        for scene in episode['scenes']:
            media=scene.get('data',{})
            files.extend(file_path(media[k]) for k in ['image','compare','video'] if media.get(k))
            files.extend(file_path(n) for n in media.get('frames',[]))
        files.extend(file_path(n) for n in ['workflow.py','browser.mjs','render-worker.mjs','qa_dom_check.mjs','scan_mp4.mjs'])
        files += [file_path('episode.json'), file_path('index.html'), file_path('render.mjs'), file_path('check.py'), file_path('review.py'), file_path(episode['audio']), file_path(episode['subtitles'])]
        files += [x for x in (ROOT / 'skills/video-generator').rglob('*') if x.is_file() and x.suffix in ('.js', '.css', '.mjs')]
    if args.stage == 'video_final':
        video = file_path(args.artifact[0])
        if video.suffix.lower() != '.mp4':
            raise ValueError('成片证据须为 MP4')
        probe = subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(video)], capture_output=True, text=True, encoding='utf-8')
        if probe.returncode != 0:
            raise ValueError('成片无法读取；检查 ffprobe 与文件')
        metadata = json.loads(probe.stdout)
        streams = metadata.get('streams', [])
        video_stream = next((s for s in streams if s.get('codec_type') == 'video'), None)
        if not video_stream or not any(s.get('codec_type') == 'audio' for s in streams):
            raise ValueError('成片缺少视频轨或音轨')
        episode = json.loads((ROOT / 'episode.json').read_text(encoding='utf-8'))
        resolution = episode['video_style']['resolution']
        if resolution not in ('1920x1080', '2560x1440') or type(episode['video_style']['fps']) is not int or not 1 <= episode['video_style']['fps'] <= 60:
            raise ValueError('项目视频规格无效')
        expected_width, expected_height = map(int, resolution.split('x'))
        if video_stream.get('width') != expected_width or video_stream.get('height') != expected_height or Fraction(video_stream.get('avg_frame_rate', '0/1')) != episode['video_style']['fps']:
            raise ValueError('成片分辨率或帧率与本期配置不符')
        if abs(float(metadata.get('format', {}).get('duration', 0)) - float(episode['duration'])) > 0.15:
            raise ValueError('成片时长与项目时长不符')
        decoded = subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-i', str(video), '-map', '0:v:0', '-map', '0:a:0', '-f', 'null', '-'], capture_output=True)
        if decoded.returncode != 0:
            raise ValueError('成片音视频完整解码失败')
    if args.stage == 'cover':
        for name in args.artifact:
            picture = file_path(name)
            if picture.suffix.lower() not in ('.png', '.jpg', '.jpeg', '.webp'):
                raise ValueError('封面证据须为图片文件')
            probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'json', str(picture)], capture_output=True, text=True, encoding='utf-8')
            meta = json.loads(probe.stdout) if probe.returncode == 0 else {}
            if not meta.get('streams') or not meta['streams'][0].get('width') or not meta['streams'][0].get('height'):
                raise ValueError('封面文件无法读取: ' + name)
    records = {str(x.relative_to(ROOT)).replace('\\', '/'): digest(x) for x in files}
    for stage in STAGES[index:]:
        state['reviews'].pop(stage, None)
    state['reviews'][args.stage] = {'result': 'PASS', 'user_approved': args.user_approved, 'files': records, 'recorded_at': datetime.now(timezone.utc).isoformat(timespec='seconds')}
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'[PASS] 已登记 {args.stage}；记录只证明证据未变化')

if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError, ZeroDivisionError, json.JSONDecodeError) as exc:
        sys.exit('[BLOCKED] ' + str(exc))
