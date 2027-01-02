# Assets: keep everything, reuse only what fits

Owner, 2027-01-02: bring the best output, not the one that works with what we already have. A saved asset is used only when it fits like
a piece of a puzzle. If not, a new one is made.

1. Describe what the shot needs first. Look in the library second.
2. `python3 ved3d/engine/library.py fit films/<id>/assets.json`

| Answer | When | What to do |
|---|---|---|
| REUSE | nothing has to change, including the side the camera sees | load it |
| VARIANT | exactly one thing differs (angle, time, weather, season) | copy the builder, change it, save under a new name |
| NEW | a different kind, city, era or mood | build it, save it, tag it |

3. Examples. Saved: a city street with low shops. Needed: glass towers at night = NEW. The same street from a roof = VARIANT. An army
   station, a port, a hospital ward = NEW. The same snowy summit for another climbing story, same side = REUSE.
4. The tool's answer is a floor, not a pass. If it says REUSE and the picture looks borrowed, build a new one.
5. Each place is its own file in `assets/places/`, each person in `assets/cast/`, with its builder in `worlds/`. Saved files are never
   overwritten by a later film.
6. Ved himself is the one constant.
