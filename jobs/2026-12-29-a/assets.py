# 2026-12-29-a: "Reindeer eyes turn blue every winter" (scale-shock; reindeer-herder Ved).
# Built from the November reference builds jobs/2026-11-29-a / 2026-11-30-a (dressed sets with wide / medium / low
# plates + Blender cut-outs). Set: the herders' camp on the tundra (log hut with warm windows, birches, corral fence,
# sled, lantern post, lichen patches, a herd of our own reindeer) in polar-night winter and in midnight-sun summer.
# Plates: tw_wide, tw_herd, tw_low, tw_lichen, tw_lichen_uv (winter); ts_wide, ts_herd (summer).
# Cut-outs: rd_gold, rd_blue (a reindeer head with shining eyes).
import math, os
exec(open(os.path.join(ROOT, "jobs/2026-12-29-a/shots/herdkit.py")).read())

ONLY = os.environ.get("BK_ONLY", "")
S = 24


def want(n):
    return not ONLY or n in ONLY.split(",")


def lichen_front(uv):
    for k, (x, y) in enumerate([(0.2, 1.6), (0.9, 2.3), (-0.5, 2.6), (1.5, 1.4)]):
        lichen_patch(x, y, 0.32, seed=70 + k, uv=uv)


if any(want(n) for n in ("tw_wide", "tw_herd", "tw_low")):
    reset(1080, 1920, 30, 0.1, samples=S, bloom=0.3, exposure=0.2)
    camp("winter")
    if want("tw_wide"):
        camera((0.3, -2.4, 1.5), (0.0, 6.0, 1.45), lens=20, fstop=8.0)
        still("plate_tw_wide", 1080, 1920, S)
    if want("tw_herd"):
        drop_cams(); camera((-0.2, 0.0, 1.3), (-3.0, 5.6, 1.05), lens=27, fstop=5.0)
        still("plate_tw_herd", 1080, 1920, S)
    if want("tw_low"):
        drop_cams(); cam, _ = camera((1.2, -2.2, 0.38), (-0.8, 6.0, 2.4), lens=19, fstop=6.0)
        dutch(cam, 3)
        still("plate_tw_low", 1080, 1920, S)

for uv in (False, True):
    n = "tw_lichen_uv" if uv else "tw_lichen"
    if want(n):
        reset(1080, 1920, 30, 0.1, samples=S, bloom=0.3, exposure=0.2 if not uv else 0.0)
        camp("winter", uv=uv)
        lichen_front(uv)
        camera((0.6, -0.6, 1.05), (0.4, 2.8, 0.1), lens=24, fstop=7.0)
        still("plate_" + n, 1080, 1920, S)

if any(want(n) for n in ("ts_wide", "ts_herd")):
    reset(1080, 1920, 30, 0.1, samples=S, bloom=0.25, exposure=0.0)
    camp("summer")
    if want("ts_wide"):
        camera((0.3, -2.4, 1.5), (0.0, 6.0, 1.45), lens=20, fstop=8.0)
        still("plate_ts_wide", 1080, 1920, S)
    if want("ts_herd"):
        drop_cams(); camera((-0.2, 0.0, 1.3), (-3.0, 5.6, 1.05), lens=27, fstop=5.0)
        still("plate_ts_herd", 1080, 1920, S)

for season in ("gold", "blue"):
    if want("rd_" + season):
        reset(800, 800, samples=32, transparent=True, bloom=0.4)
        world_hdri("studio", 0.6, backdrop=None)
        area_light((-2, -3, 3), (0, 0, 1.2), 600, 3, "#fff0dc", "k")
        area_light((2.5, 2.5, 2), (0, 0, 1.2), 300, 2, "#d0e8ff", "r")
        herd_mats("summer" if season == "gold" else "winter", glow=9.0)
        reindeer(0, 0, 0, s=1.0, seed=2, name="hd")
        sprite_camera((0.2, 0, 1.25), dist=4.6, height=0.35, lens=50, azimuth=55)
        still("rd_" + season, 800, 800, 32, transparent=True, crop=True)
