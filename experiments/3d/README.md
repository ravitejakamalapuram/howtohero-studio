# 3D experiments

Realistic Blender stills for How To Hero. Run:

    blender -b -P jet_real.py -- 1.0 64 jet.png

The studio HDRI (Poly Haven, CC0) is downloaded on first run.

Animated version (96 frames at 12 fps): `python anim.py 1 24 frames_dir`

GPS and rocket landing: `TIMELINE=timeline.json python gps_anim.py 1 16 frames` (same for `rocket_anim.py`), then `python compose.py WORKDIR out.mp4`. Earth textures come from the `three-globe` npm package (`npm pack three-globe`), the sea sky is Poly Haven's `qwantani_dusk_2_puresky` (CC0). `TEX` in `lib.py` and the mascot path in `compose.py` are session paths; change them before rerunning.
