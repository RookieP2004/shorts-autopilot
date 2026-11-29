# 2026-11-29-c: "Can you spot the fake shop?" (scale-shock + quiz; Game-show-host Ved runs "SPOT THE FAKE").
# Set: the quiz stage (glossy violet floor, marquee-bulb wall, giant screen with three fictional sneaker shops A/B/C,
# podiums A/B/C, trusses with coloured spots, the host lectern). Plates: gs_wide, gs_host (closer, by the lectern),
# gs_low (low hero, Dutch tilt). Foreground: fg_gs_wide (podiums only, to stand contestants behind them).
# Cut-outs: one fake pop-up store (thumbnail / payoff prop).
import math, os
exec(open(os.path.join(ROOT, "jobs/2026-11-29-c/shots/shopkit.py")).read())


def drop_cams():
    for o in list(bpy.data.objects):
        if o.type == "CAMERA" or o.name.startswith("cam_target"):
            bpy.data.objects.remove(o)


reset(1080, 1920, 30, 0.1, samples=32, bloom=0.3, exposure=0.1)
full_stage()
camera((0.0, -6.2, 1.7), (0.0, 3.0, 1.9), lens=22, fstop=8.0)
still("plate_gs_wide", 1080, 1920, 32)
pods = [o for o in bpy.data.objects if o.name.startswith("pod") or o.name.startswith("Cylinder")]
pods = [o for o in bpy.data.objects if o.name.startswith("podA") or o.name.startswith("podB") or o.name.startswith("podC")]
still("fg_gs_wide", 1080, 1920, 32, only=pods)
drop_cams(); camera((-1.2, -2.6, 1.55), (-2.2, 1.5, 1.35), lens=28, fstop=4.0)
still("plate_gs_host", 1080, 1920, 32)
drop_cams(); cam, _ = camera((1.6, -3.6, 0.4), (-0.2, 3.0, 2.2), lens=20, fstop=6.0)
dutch(cam, -4)
still("plate_gs_low", 1080, 1920, 32)

reset(800, 800, samples=40, transparent=True, bloom=0.3)
world_hdri("studio", 0.5, backdrop=None)
area_light((-2, -3, 3), (0, 0, 0.5), 500, 3, "#fff0dc", "k")
area_light((2.5, 2.5, 2), (0, 0, 0.5), 350, 2, "#ff9ad5", "r")
store((0, 0, 0), seed=1)
sprite_camera((0, 0, 0.55), dist=3.0, height=0.6, lens=50, azimuth=-22)
still("store", 800, 800, 40, transparent=True, crop=True)
