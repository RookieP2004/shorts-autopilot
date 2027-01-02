---
name: ved-3d-explainer
description: Make an experimental 3D Ved explainer in Blender, step by step, with the 3D Style Map and asset library. Use for "3D Ved video", "Blender Ved" or "the 3D method", never for the daily 2D Shorts.
---

# Ved 3D explainer (experimental)

The 3D twin of the 2D method. It lives in RookieP2004/shorts-autopilot, folder `ved3d/`, beside the 2D method. The 2D files (docs/, autopilot/, channel/atlas, the shorts-autopilot skill) is never changed from here. Nothing is posted: the film goes to the owner.

## Start
1. Attach the repo with add_repo (access push), clone it, and use `main` (the 3D method sits in `ved3d/`; see `docs/methods.md`). Install as in the shorts-autopilot skill, section 0 (Python packages, voice models, instruments). `pip install bpy` gives cloud Blender for stills.
2. Run the shared idea process first (`docs/idea-root.md`), exactly as for a 2D video. Log lines end with `| method: 3d`.
3. Read `ved3d/docs/method-3d.md` in full, then `assets-3d.md`, `style-map-3d.md`, `keyword-ladder-3d.md`, `graphics-checklist-3d.md`. The method is the law: nine steps, in order, every sub-step, each with its check.
4. Check that the owner's Blender answers through Blender MCP. If it does not, do steps 1-4 and stills in the cloud, and say what is waiting.

## The nine steps in one breath
1 Idea and facts, with sources. 2 Script for the ear; every line has an action. 3 Voice first; `timing.json` is the clock. 4 Storyboard: places, assets, styles, acting, camera, numbers; two stills per shot looked at. 5 Shots in Blender. 6 Edit. 7 Sound. 8 Nine gates. 9 Deliver to the owner.

## Rules that must never slip
- **Assets.** Write down what the shot needs before looking in the library. Reuse a saved asset only if it fits like a puzzle piece: same kind, place, era, mood and camera side. One difference = a new variant. More = build a new one. The best picture decides, not convenience. Save and tag everything new (`engine/library.py`); never edit a saved one.
- **Styles.** Two or more per shot, chosen by meaning with `engine/atlas3d.py plan`. Never a style or pair used in an earlier film. If a surface looks generic, write a new one in `engine/style3d.py`.
- **Ved.** Same face and body in every film; clothes, props and role change. If a style hides him, change the style.
- **Movement.** Springs, arcs, wind-up, planted feet, eyes first. Never boxy. Other people have their own business.
- **Keep** the house number chips, stamps, process graphics, captions, voice, music and moving camera.
- **His computer.** Heavy work runs in a separate background Blender, frame by frame, never in his open window. Drawn styles render with CUDA, physical ones with OptiX (`engine/film.py` picks).
- No paid generation. No voice recordings, tokens or private data in the repo.

## Commands
```
python3 ved3d/engine/library.py fit ved3d/films/<id>/assets.json
python3 ved3d/engine/atlas3d.py plan ved3d/films/<id>/needs.json
python3 ved3d/engine/film.py -- <film dir> <out> 0:20,1:30 45 8      # stills
blender -b -P ved3d/engine/film.py -- <film dir> <out> 3 100 10      # one full shot, on his GPU
python3 ved3d/engine/finish.py <film dir> <frames> <clips> all wipes.json
```
Copy `ved3d/films/2027-01-02-m1-summit/` (shots.py, needs.json, assets.json, cues.py) and its `jobs/` folder as the pattern for a new film. Change everything except the structure.

## After the film
Send the video with what was checked and what failed, in plain words. Put his notes into `method-3d.md` the same day. Commit only `ved3d/`, the film's `jobs/` folder and the shared memory files.
