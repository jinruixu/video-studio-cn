"""Mix authorized effects at their final timeline offsets. No automatic gain normalization."""
import argparse, json, subprocess
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('plan');p.add_argument('output');a=p.parse_args()
plan=json.loads(Path(a.plan).read_text(encoding='utf8'))
cmd=['ffmpeg','-n','-v','error'];filters=[];labels=''
for i,e in enumerate([{'file':plan['voice'],'ms':0}]+plan['effects']):
 f=e['file'];ms=int(e['ms'])
 if ms<0:raise ValueError('negative time')
 cmd+=['-i',f]
 channels=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=channels','-of','csv=p=0',f]))
 pan='pan=stereo|c0=c0|c1=c0,' if channels==1 else ''
 filters.append(f'[{i}:a]aresample=48000,{pan}volume={float(e.get("gain",1))},adelay={ms}:all=1[a{i}]')
 labels+=f'[a{i}]'
filters.append(labels+f'amix=inputs={len(filters)}:duration=first:normalize=0,alimiter=limit=0.97:level=false:latency=true[out]')
subprocess.run(cmd+['-filter_complex',';'.join(filters),'-map','[out]','-ar','48000','-ac','2',a.output],check=True)
