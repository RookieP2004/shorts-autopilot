---
name: "ved-3d-explainer"
description: "Make a 3D Ved explainer or 3D story film in Blender, step by step, with the 3D Style Map and asset library. Use for 3D Ved videos, the 3D method, or a day planned as 3D, never for the 2D Shorts."
---

# Ved 3D explainer

The 3D twin of the 2D method. It lives in RookieP2004/shorts-autopilot, folder `ved3d/`, beside the 2D method (`docs/methods.md`: left is 2D, right is 3D, one shared root). The 2D files and skill are never changed from here. Live since 2027-01-04: the week is in `docs/methods.md`, the 3D queue in `python3 -m autopilot.queue3d`.

## Start
1. Attach the repo with add_repo (access push), clone it (branch `main`; if `ved3d/` is not there yet, branch `ved3d`). Install as in the shorts-autopilot skill, section 0 (Python packages, voice models, instruments). `pip install bpy` gives cloud Blender for stills.
2. Find the idea by the shared process, `docs/idea-root.md`, exactly as for a 2D video: same lanes, weights, ideas and lessons. If the owner gave the topic, only check the facts.
3. Read `ved3d/docs/method-3d.md` in full, then `assets-3d.md`, `style-map-3d.md`, `keyword-ladder-3d.md`, `graphics-checklist-3d.md`. The method is the law: nine steps, in order, every sub-step, each with its check.
4. Read `next-time-3d.md` (weak points; fix at least two), `docs/sound-reference.md` and `laptop.md`.
5. Start from `ved3d/films/_blank/`. Write `design.json` first.

## The owner's PC: ask first, always
Steps 1-4 and all stills are made in the cloud. Nothing runs on his PC until he says yes that day: send the pop-up (push notification plus question) as in `laptop.md`, mostly for the night. Silence is a no. After his yes: `queue3d permit`, the open lines of `pc-list.md`, then `laptop/night.py`. He says stop: stop at once. The night run never uploads; it marks the film `ready` and the day's slot posts it at the usual time.

## The nine steps in one breath
1 Idea and facts, with sources. 2 Script for the ear; every line has an action. 3 Voice first; `timing.json` is the clock. 4 Storyboard: places, assets, styles, acting, camera, numbers; two stills per shot looked at. 5 Shots in Blender. 6 Edit. 7 Sound. 8 Nine gates. 9 Push to the `media3d` branch and `queue3d ready`.

## Rules that must never slip
- **Assets.** Write down what the shot needs before looking in the library. Reuse a saved asset only if it fits like a puzzle piece: same kind, place, era, mood and camera side. One difference = a new variant. More = build a new one. The best picture decides, not convenience. Save and tag everything new (`engine/library.py`); never edit a saved one.
- **Styles.** Two or more per shot, chosen by meaning with `engine/atlas3d.py plan`. Never a style or pair used in an earlier film. If a surface looks generic, write a new one in `engine/style3d.py`.
- **The formula, never the film.** An approved film proves the method and sets the quality. Its order, places, analogy, jokes, cameras, styles, chips and code are never the pattern for the next one. `python3 ved3d/engine/fresh.py ved3d/films/<film>` must say PASS before asking to render.
- **Inside Ved's home** (kitchen, bedroom, any room): the special home look, `"special": "home"` in needs.json, nothing on top. It may repeat and should come back often. Its motion is the reference for every film: one object to follow, a close camera that travels, landings you feel.
- **Ved.** Same face and body in every film; clothes, props and role change. If a style hides him, change the style.
- **Movement.** Springs, arcs, wind-up, planted feet, eyes first. Never boxy. Other people have their own business.
- **Keep** the house number chips, stamps, process graphics, captions, voice, music and moving camera.
- **His computer.** Only after his yes. Heavy work runs in a hidden background Blender at low priority, one shot at a time, never in his open window, never two renders at once. `engine/film.py` picks the graphics mode.
- No paid generation. No voice recordings, tokens or private data in the repo.

## Commands
```
python3 ved3d/engine/library.py fit ved3d/films/<id>/assets.json
python3 ved3d/engine/atlas3d.py plan ved3d/films/<id>/needs.json
python3 ved3d/engine/film.py -- <film dir> <out> 0:20,1:30 45 8      # stills
python3 ved3d/engine/fresh.py ved3d/films/<id>                        # is it new?
python3 -m autopilot.queue3d tomorrow | status | prepared | permit | ready
python3 -m autopilot.soundref jobs/<id>/job.json                      # sound against the toast film
python3 ved3d/engine/finish.py <film dir> <frames> <clips> all wipes.json
```
Never copy an old film's folder. Read old `shots.py` files only to see how a helper is called.

## After the film
Say what was checked and what failed, in plain words. Update `next-time-3d.md`. Put his notes into `method-3d.md` the same day. A posted film's line in the shared `log.md` ends with `| method: 3d`. Commit only `ved3d/`, the film's `jobs/` folder and the shared memory files.