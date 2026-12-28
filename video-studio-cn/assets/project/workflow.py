"""Director decisions and locked evidence. All evidence stays inside this episode."""
import json, re, hashlib, argparse, shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
STATE=ROOT/'PROJECT_STATE.md'
def load():
 return json.loads(STATE.read_text(encoding='utf8').split('```json\n')[1].split('\n```')[0])
def save(d):
 STATE.write_text('# 本期制作状态\n\n```json\n'+json.dumps(d,ensure_ascii=False,indent=2)+'\n```\n',encoding='utf8')
def path(name):
 p=(ROOT/name).resolve()
 if not p.is_relative_to(ROOT) or not p.is_file() or not p.stat().st_size or p==STATE: raise ValueError('无效证据 '+name)
 return p
def sha(name):
 h=hashlib.sha256()
 with path(name).open('rb') as f:
  for part in iter(lambda:f.read(1048576),b''):h.update(part)
 return h.hexdigest()
def stamp(s):
 return hashlib.sha256(json.dumps(s,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def fresh(d):
 for name,h in d['evidence'].items():
  try:
   if sha(name)!=h:return False
  except (ValueError,OSError):return False
 return True
def validate(ep):
 d=load();err=[]
 if d['video_style'] not in ('warm-journal','apple-workbench') or ep['video_style']['primary']!=d['video_style']:err.append('风格轨未锁定或不一致')
 if d['step']>=1 and any(ep.get(k)!=v for k,v in d['final_assets'].items()):err.append('终版素材指针变化')
 if not fresh(d):err.append('证据过期')
 scenes=ep['scenes'];ids=[s.get('id') for s in scenes]
 if not all(ids) or len(set(ids))!=len(ids):err.append('幕 ID')
 for k,h in d['locked_scenes'].items():
  if k not in ids or stamp(scenes[ids.index(k)])!=h:err.append('锁幕变化 '+k)
 actions=[s.get('data',{}).get('action') for s in scenes]
 if len(set(filter(None,actions)))<5 or any(a and a==b for a,b in zip(actions,actions[1:])):err.append('动作不足五种或邻幕重复')
 for s in scenes:
  if s.get('roll') not in ['A-Roll','B-Roll'] or s.get('mode') not in ['motion-heavy','balanced-explainer','tutorial-guided']:err.append('镜头形态或模式 '+str(s.get('id')))
  if d['video_style']=='warm-journal' and re.search('#(?:1F5650|376A60|556B2F|E11D48)',json.dumps(s),re.I):err.append('暖手账禁色')
 return err
def gate(ep,step):
 if not ep.get('workflowVersion'):return
 d=load()
 if d['step']<step or not fresh(d) or d['video_style']!=ep['video_style']['primary']:raise ValueError('导演流程未完成或证据变化')
 if step>=6 and (d['qa']!='PASS' or validate(ep)):raise ValueError('预检失效')
def advance(args):
 import review
 ep=json.loads(path('episode.json').read_text(encoding='utf8'))
 d=load();n=args.step
 if not ep.get('workflowVersion') or d['step']!=n-1 or not fresh(d):raise ValueError('期次、步骤或证据异常')
 if review.statuses(review.read_state())['voice']!='PASS':raise ValueError('先通过配音')
 if n in (1,2,4) and not args.user_approved:raise ValueError('缺少明确拍板')
 names=list(args.evidence)
 report=path(args.report).read_text(encoding='utf8');names.append(args.report)
 if not re.search('^(RESULT|VERDICT): PASS$',report,re.M) or re.search('^(RESULT|VERDICT): (FAIL|PENDING)',report,re.M):raise ValueError('报告待复核')
 if n==1:
  char=path(ep['char_srt']).read_text(encoding='utf-8-sig')
  parts=re.split(r'\n\s*\n',char.strip());last=0
  for part in parts:
   lines=part.splitlines()
   if len(lines)!=3 or len(lines[2].strip())!=1:raise ValueError('每条一个字')
   def sec(st):
    h,m,v=st.replace(',','.').split(':');return int(h)*3600+int(m)*60+float(v)
   a,b=map(sec,lines[1].split(' --> '))
   if a<last or b<=a or b>ep['duration']+.03:raise ValueError('字级时间冲突')
   last=b
  if args.hook not in ('H01','H02','H03') or ep['video_style']['primary'] not in ['warm-journal','apple-workbench']:raise ValueError('hook / style')
  if not ep['audio'].lower().endswith('.wav') or not ep.get('char_srt'):raise ValueError('WAV 与真实字级 SRT 必需')
  names.extend([ep['audio'],ep['char_srt']])
  for h in ['H01','H02','H03']:
   base='hook-demos/'+h+'/'
   sample=json.loads(path(base+'episode.json').read_text(encoding='utf8'))
   if not 5<=sample['duration']<=10 or sample['video_style']['primary']!=ep['video_style']['primary']:raise ValueError('hook duration/style')
   for file in ['episode.json','sample.mp4','qa/sheet-1.jpg','qa/layout.json']:
    sha(base+file)
    if h==args.hook:names.append(base+file)
   layout=json.loads(path(base+'qa/layout.json').read_text(encoding='utf8'))
   if layout['issues'] or layout.get('source')!=sha(base+'episode.json'):raise ValueError('hook QA')
   if h==args.hook:
    for s in sample['scenes']:d['locked_scenes'][s['id']]=stamp(s)
   else:d['rejected'].append(h)
  d.update(video_style=ep['video_style']['primary'],hook=args.hook,final_assets={'audio':ep['audio'],'subtitles':ep['subtitles'],'char_srt':ep['char_srt']})
 if n==2:
  names.append('导演总纲.md');d['segments']=ep.get('segments',[])
  if not d['segments']:raise ValueError('缺少分段表')
 if n==3:
  assets=json.loads(path('assets.json').read_text(encoding='utf8'))
  if any(a.get('review')!='PASS' for a in assets):raise ValueError('素材未验')
  names+=['assets.json']+[a['file'] for a in assets]
 if n==4:
  for k,h in d['locked_scenes'].items():
   if not any(s.get('id')==k and stamp(s)==h for s in ep['scenes']):raise ValueError('已锁开场不一致')
  scenes=[s for s in ep['scenes'] if s['id'] in args.lock]
  if not scenes or not 30<=sum(s['end']-s['start'] for s in scenes)<=40:raise ValueError('活母本时长')
  for s in scenes:d['locked_scenes'][s['id']]=stamp(s)
 if n==5:
  if d['segments']!=ep.get('segments'):raise ValueError('分段表变化')
  names.extend('briefs/'+seg['id']+'.md' for seg in d['segments'])
  if validate(ep):raise ValueError(validate(ep))
 if n==6:
  if validate(ep):raise ValueError(validate(ep))
  qa=json.loads(path('reports/qa/layout.json').read_text(encoding='utf8'))
  if qa.get('source')!=sha('episode.json') or qa['issues'] or not qa['frames'] or not re.search('^VERDICT: PASS$',report,re.M):raise ValueError('盲审或布局待复核')
  names+=['episode.json','reports/qa/layout.json']+['reports/qa/'+f['name'] for f in qa['frames']]
  names.extend(['index.html','render.mjs','render-worker.mjs','browser.mjs','check.py','review.py','qa_dom_check.mjs'])
  names.extend(p.relative_to(ROOT).as_posix() for p in (ROOT/'skills/video-generator').rglob('*') if p.suffix in ('.css','.js','.mjs'))
  if ep.get('mix'):names.append(ep['mix'])
  d['qa']='PASS'
 d.setdefault('steps',{})[str(n)]=list(set(names)-set(d['evidence']))
 d['evidence'].update({name:sha(name) for name in names})
 if n==1:
  for h in d['rejected']:
   dest=ROOT/'历史版本'/h
   if dest.exists():raise ValueError('历史版本已存在')
  for h in d['rejected']:shutil.move(ROOT/'hook-demos'/h,ROOT/'历史版本'/h)
 d['step']=n;save(d)
def reopen(n):
 d=load()
 if n<2 or n>d['step']:raise ValueError('重做步骤无效，已锁开场另建对照期')
 for i in range(n,7):
  for key in d.get('steps',{}).pop(str(i),[]):d['evidence'].pop(key,None)
 d.update(step=n-1,qa='未验证')
 save(d)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--step',type=int,choices=range(1,7),required=True);p.add_argument('--report',required=True);p.add_argument('--evidence',action='append',default=[]);p.add_argument('--lock',action='append',default=[]);p.add_argument('--hook');p.add_argument('--user-approved',action='store_true')
 p.add_argument('--reopen',action='store_true')
 args=p.parse_args()
 if args.reopen:
  if not args.user_approved:raise ValueError('需确认返修范围')
  path(args.report);reopen(args.step)
 else:advance(args)
