#!/usr/bin/env python3
import json, math, shutil, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
import argparse,re
opts=argparse.ArgumentParser()
opts.add_argument('--episode',default='episode.json')
opts.add_argument('--dom',action='store_true')
opts.add_argument('--cpu-only',action='store_true')
opts.add_argument('--browser')
args=opts.parse_args()
STYLES={'apple-workbench','warm-journal','bento-grid','paper-collage','ink-wash'}
errors=[]
try:
 d=json.loads((ROOT/args.episode).read_text(encoding='utf-8'))
 for key in ['audio','subtitles']+(['mix'] if d.get('mix') else []):
  p=d.get(key,'')
  if not isinstance(p,str) or not p or Path(p).is_absolute() or not (ROOT/p).resolve().is_relative_to(ROOT) or not (ROOT/p).is_file(): errors.append('缺少输入 '+key)
 v=d.get('video_style',{}); primary=v.get('primary'); duration=d.get('duration'); scenes=d.get('scenes',[])
 if primary not in STYLES: errors.append('不支持的主风格')
 if v.get('resolution') not in ('1920x1080','2560x1440') or type(v.get('fps')) is not int or not 1<=v['fps']<=60: errors.append('仅支持横屏 1920x1080 / 2560x1440，帧率须为 1–60 的整数')
 if not isinstance(duration,(int,float)) or not math.isfinite(duration) or duration<=0: errors.append('总时长无效')
 overrides=v.get('segment_overrides',[]); route={}
 if not isinstance(overrides,list): errors.append('segment_overrides 必须是列表');overrides=[]
 for o in overrides:
  if not isinstance(o,dict) or not isinstance(o.get('segment'),str) or not o['segment'] or o['segment'] in route: errors.append('分段覆盖无效或重复');continue
  choices=o.get('styles') if o.get('mode')=='multi-clip' else [o.get('style')]
  if not isinstance(choices,list) or not choices or any(x not in STYLES for x in choices): errors.append('分段覆盖风格无效');continue
  route[o['segment']]=choices
 last=0
 for i,s in enumerate(scenes):
  start=s.get('start');end=s.get('end')
  if not all(isinstance(n,(int,float)) and math.isfinite(n) for n in (start,end)) or start!=last or end<=start: errors.append('场景不连续或时间无效: '+str(i+1));continue
  last=end
  if s.get('style',primary) not in STYLES: errors.append('未知风格: '+str(i+1))
  if s.get('segment') in route:
   choices=route[s['segment']]; index=s.get('clip_index',0)
   if not isinstance(index,int) or index<0 or index>=len(choices): errors.append('风格分段索引无效: '+str(i+1))
  def fields(obj):
   if isinstance(obj,dict):
    for k,val in obj.items():
     if isinstance(val,str) and val and k not in ('image','video','compare','segment','style','id','action','marker','roll','mode','asset','src','alt','kind','color','className','type'):
      t=obj.get(k+'_at')
      if not isinstance(t,(int,float)) or not math.isfinite(t) or not 0<=t<end-start: errors.append('文字缺少有效揭示时间: '+k)
     elif isinstance(val,(dict,list)): fields(val)
   elif isinstance(obj,list):
    for x in obj: fields(x)
  data=s.get('data',{})
  fields(data)
  for key in ['image','video','compare','frames']:
   for name in (data.get(key,[]) if key=='frames' else [data.get(key)]):
    if name is not None and (Path(name).is_absolute() or not (ROOT/name).resolve().is_relative_to(ROOT) or not (ROOT/name).is_file()):errors.append('missing media '+str(name))
  act=data.get('action')
  if act and not re.fullmatch('C(0[1-9]|1[0-6])',act):errors.append('action id')
  if act=='C15' and (not data.get('values') or len(data['values'])>9 or max(data['values'])<=0 or 'values_at' not in data):errors.append('C15 values/values_at')
  if act=='C14' and not 0<=data.get('ratio',-1)<=1:errors.append('C14 ratio')
  if act=='C05' and data.get('action_at',data.get('title_at',0))<data.get('speech_at',0):errors.append('G11')
 styles={route[s['segment']][s.get('clip_index',0)] if s.get('segment') in route else s.get('style',primary) for s in scenes}
 if len(styles)>1:print('[WARN] mixed video_style',sorted(styles))
 if d.get('workflowVersion') and not args.episode.startswith('hook-demos/'):
  from workflow import validate
  errors.extend(validate(d))
 
 if d.get('events'):
  events=json.loads((ROOT/d['events']).read_text(encoding='utf8'))
  if v['fps']!=60:errors.append('events requires 60fps')
  for sid,entries in events.items():
   scene=next((s for s in scenes if s.get('id')==sid),None)
   previous=-1
   for entry in entries:
    f=entry['frame']
    if not scene or type(f)!=int or not previous<f<(scene['end']-scene['start'])*60:errors.append('invalid event frame')
    previous=f
    for name in entry.get('frames',[]) or [entry['image']]:
     if Path(name).is_absolute() or not (ROOT/name).resolve().is_relative_to(ROOT) or not (ROOT/name).is_file():errors.append('invalid event asset')
 if not scenes or last!=duration: errors.append('场景未完整覆盖时长')
 for tool in ('node','ffmpeg','ffprobe'):
  if not shutil.which(tool): errors.append('未找到 '+tool)
 if isinstance(duration,(int,float)) and isinstance(d.get('audio'),str) and (ROOT/d['audio']).is_file() and shutil.which('ffprobe'):
  result=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(ROOT/(d.get('mix') or d['audio']))],capture_output=True,text=True)
  try:
   if result.returncode or float(result.stdout.strip())+0.03<duration: errors.append('音频短于视频时长或无法解码')
  except ValueError: errors.append('无法读取音频时长')
except (ValueError,OSError,TypeError,IndexError,KeyError) as e: errors.append(str(e))
if errors:
 for e in errors: print('[FAIL]',e)
 sys.exit(1)
print('[PASS] 数据结构与输入文件；视觉、声音和预览确认需人工验证')

if args.dom:
 sys.exit(subprocess.call(['node',str(ROOT/'qa_dom_check.mjs'),'--episode',args.episode]+(['--cpu-only'] if args.cpu_only else [])+(['--browser',args.browser] if args.browser else [])))
