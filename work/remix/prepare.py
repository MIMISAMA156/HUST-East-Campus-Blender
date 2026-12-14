from pathlib import Path
import subprocess
here = Path(__file__).resolve().parent
video = here.parents[1] / 'outputs' / 'Between_Two_Wings_Clean_ProRes.mov'
if not video.exists():
    raise SystemExit('Render the clean master with work/film.py first.')
subprocess.run(['ffmpeg','-v','error','-y','-ss','6','-i',str(video),'-frames:v','1',str(here/'reveal.png')],check=True)
