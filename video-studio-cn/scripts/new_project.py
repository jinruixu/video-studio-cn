"""Create a clean episode without modifying the installed skill."""
import argparse
import json
from pathlib import Path
import shutil
import wave

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    parser.add_argument('--demo',action='store_true')
    parser.add_argument('--style',choices=['warm-journal','apple-workbench'],default='warm-journal')
    args=parser.parse_args()
    skill=Path(__file__).resolve().parents[1]
    folder=args.directory.resolve()
    if folder.is_relative_to(skill) or folder.exists():
        parser.error('Choose a new directory outside the installed Skill.')
    shutil.copytree(skill/'assets/project',folder,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    for name in ('assets','briefs','reports','output','tests','历史版本','hook-demos/H01','hook-demos/H02','hook-demos/H03'):
        (folder/name).mkdir(parents=True,exist_ok=True)
    with wave.open(str(folder/'demo/silence.wav'),'wb') as silence:
        silence.setparams((1,2,16000,0,'NONE','NONE'))
        silence.writeframes(bytes(8*16000*2))
    state=(folder/'skills/video-generator/references/project-state.template.md').read_text(encoding='utf8')
    (folder/'PROJECT_STATE.md').write_text(state,encoding='utf8')
    if args.demo:
        shutil.copyfile(folder/'demo/episode.json',folder/'episode.json')
    else:
        episode=dict(workflowVersion='2.1',title=folder.name,video_style=dict(primary=args.style,resolution='2560x1440',fps=60),audio='assets/voice.wav',subtitles='assets/subtitles.srt',char_srt='assets/characters.srt',duration=0,segments=[],scenes=[])
        (folder/'episode.json').write_text(json.dumps(episode,ensure_ascii=False,indent=2),encoding='utf8')
    print('Created',folder.name,'demo' if args.demo else '2.1')
if __name__=='__main__':
    main()
