"""Ranked Villain, Episode 1: In This World, You're Ranked Hero or Villain at 10... I Got VILLAIN. The world, cast and runner are in villain_world.py; the shots are in villain1_shots.py.
python villain1.py --out DIR [--shots a,b] [--fps 60] [--scale 1] [--samples 24] [--part k/n] [--chunk k/n] [--times 0.2,0.8] [--list]   (frames: DIR/f_00456.jpg ... f_08453.jpg at 60 fps, numbered on the film's clock; 0 to 7.6 s is dark_milo.py)
--part k/n deals the frames out in blocks of 30 (as onelie.py; every process then builds the whole film, about 7 GB of memory); --chunk k/n cuts the film into n pieces in order (a process builds only its own sets and people).
Local CPU test renders (Mesa llvmpipe): run `sysctl -w vm.max_map_count=4000000` first or the process segfaults after ~8 frames."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import villain_world as VW
VW.TMAP = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "villain1_timemap.json")))  # the new voice (made by voice_map.py): the shots keep their own story clock. The film runs 7.6 s to 140.9 s; dark_milo.py makes 0 to 7.6 s
VW.film(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.environ.get("VSHOTS", "villain1_shots.py")), END=123.0, out="out/villain1")  # the voice is 122.49 s; the last word ("because...") ends at 122.40
