# Start here, never from an old film
Make `ved3d/films/<film>/` with these files, written fresh from this film's own story:
`design.json` (ten ideas, one line each; `engine/fresh.py` lists them), `needs.json`, `assets.json`, `shots.py`, `cues.py`, `grade.json`,
`wipes.json`, `timing.json` (from step 3), `next.json` (the weak points this film fixes, `docs/next-time-3d.md`).

Older films are read for one thing only: how to call a helper. Nothing else crosses over: not the places in order, the joke, the camera plan,
the style list, the chip layout, the props or the number of shots. `shots.py` is one function per line plus:

    def s0(k):
        act('ved',k,[...])            # engine/shotkit.py documents act, walk, show, put, cam, light_rig
        cam(k,[...],[...],[...])
    SHOTS={0:dict(place='<place>',cast=('ved',),go=s0,lights=['<kind>'])}
