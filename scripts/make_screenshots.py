# BEGINNER READING NOTES
# Uses an isolated headless Edge browser profile to capture the generated local reports as PNG
# screenshots.
# A def names reusable instructions; for repeats; if chooses; return gives a result back.
# Follow this file as: input -> operation -> output. Lines starting with # do not run.

"""Render the local demonstration reports into actual browser screenshots.

This uses an isolated headless Edge profile. It does not read the user's normal
browser profile or visit external sites. Source values come from query outputs.
"""

from pathlib import Path
import subprocess
import sys
from project import ROOT, dump_json


# Easy explanation: Open the local report pages using an isolated headless browser profile and
# save screenshots with a manifest.
def main():
    executable=Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
    if not executable.exists():
        raise SystemExit("Edge not found here. Open the local demo HTML files and capture screenshots with your browser.")
    profile=ROOT/".browser-cache"
    screenshots=ROOT/"outputs/screenshots";screenshots.mkdir(exist_ok=True)
    jobs=[("demo_pipeline.html","01_pipeline.png",1440,1100),
          ("demo_land.html","02_land_queries.png",1440,1350),
          ("demo_observations.html","03_map_climate_graph_queries.png",1440,1850)]
    results=[]
    for html,name,width,height in jobs:
        target=screenshots/name
        command=[str(executable),"--headless","--disable-gpu","--no-first-run","--hide-scrollbars","--disable-background-networking",
                 f"--user-data-dir={profile}",f"--window-size={width},{height}","--virtual-time-budget=2500",f"--screenshot={target}",
                 (ROOT/"outputs"/html).as_uri()]
        # CREATE_NO_WINDOW keeps the renderer's helper process out of the user's way.
        completed=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=45,
                                 creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        if completed.returncode or not target.exists() or not target.read_bytes().startswith(b"\x89PNG"):
            raise RuntimeError("Screenshot rendering failed for "+html+": "+completed.stderr.decode(errors="replace")[-500:])
        results.append({"source": "outputs/"+html,"screenshot":target.relative_to(ROOT).as_posix(),"bytes":target.stat().st_size,"width":width,"height":height})
        print("Saved screenshot:",target.name)
    dump_json(ROOT/"outputs/screenshot_manifest.json",{"method":"Actual headless Edge captures of local generated query reports","screenshots":results})


if __name__=="__main__":main()
