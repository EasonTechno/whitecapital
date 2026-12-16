"""Produce OFL font subsets on Debian with fonts-noto-cjk and fonttools."""
import subprocess, pathlib
root=pathlib.Path(__file__).resolve().parents[1]
base='/usr/share/fonts/opentype/noto/Noto'
characters=''.join(p.read_text(encoding='utf8') for p in root.rglob('*.gd'))
for src,dst,text in [('SerifCJK-Bold','type','白都工业工程壹贰叁肆伍陆柒捌玖拾'),('SansCJK-Regular','text',characters),('SansCJK-Bold','bold',characters)]:
    subprocess.run(['pyftsubset',base+src+'.ttc','--font-number=2','--text='+''.join(sorted(set(text+'←↑→↓↗◆－×·°Ⅱ●■□○•＋⌖＋◇△✓▶Ⅱ…　—（）「」【】'))),'--unicodes=U+0020-007E','--layout-features=kern,locl','--output-file='+str(root/'art'/(dst+'.otf'))],check=True)
