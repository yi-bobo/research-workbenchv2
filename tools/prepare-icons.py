from pathlib import Path
from PIL import Image
p=Path('app-icon.png')
if p.exists():
 im=Image.open(p).convert('RGBA')
 if im.width!=im.height: raise ValueError('图标必须为正方形 PNG')
 d=Path('src-tauri/icons');d.mkdir(exist_ok=True)
 im.resize((512,512)).save(d/'icon.png')
 im.resize((256,256)).save(d/'icon.ico',sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])
 print('Custom application icon prepared')
else: print('Using existing app icon')
