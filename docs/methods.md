# Two methods, one root (owner, 2027-01-02)

The channel has one root and two brothers. The root finds the idea and learns from every video. Then we go left or right.

```
                 ROOT: docs/idea-root.md
        research, ideas, lanes, format weights, learning
                          |
             channel/method.json  (2D or 3D today?)
              /                                \
   LEFT: 2D method                       RIGHT: 3D method
   docs/method.md  (steps 1-9)           ved3d/docs/method-3d.md  (steps 1-9)
              \                                /
        the same log, the same stats, the same lessons
```

| | Left: 2D | Right: 3D |
|---|---|---|
| The steps, 1 to 9 | `docs/method.md` | `ved3d/docs/method-3d.md` |
| Style globe | `channel/atlas/` | `ved3d/atlas/`, browsable in `ved3d/map/` |
| Layers from idea to film | `docs/production-map.md` | `ved3d/docs/production-map-3d.md` |
| Build order of a shot | `docs/keyword-ladder.md` | `ved3d/docs/keyword-ladder-3d.md` |
| Picture checks | `docs/graphics-checklist.md` | `ved3d/docs/graphics-checklist-3d.md` |
| Assets | drawn per job | `ved3d/docs/assets-3d.md`, `ved3d/assets/` |
| Extra tool | | the owner's Blender, through Blender MCP |
| Skill | shorts-autopilot | ved-3d-explainer |
| Status | live | live since 2027-01-04; renders on the owner's PC at night, only after his yes |

## The week (owner, 2027-01-02, from Monday 2027-01-04)

| | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| Ved explainer (slot a) | 2D | 3D | 2D | 2D | 3D | 2D | 3D |
| Story film (slot b) | | | 2D pilot | 2D next part, or 3D pilot | judge the 3D pilot | next part, if one runs | next part, if one runs |
| Asked and rendered that night | Tue's Ved | | 3D pilot | Fri's Ved | 3D part | Sun's Ved | |

2D and 3D take turns; Thursday is 2D because a 3D story can go out that day. Stories: `docs/story-days.md`.
`python3 -m autopilot.method` says which one today is; `python3 -m autopilot.method plan 2027-01-05 2d` changes one day (or a weekday).
Every evening `python3 -m autopilot.queue3d tomorrow` says what 3D work tomorrow needs.

**Rules**
1. Run the root first. The topic is picked before the method is looked at, so a good idea is never lost to a technique.
2. Then follow the chosen method from its own step 1 to its step 9. Never mix steps of the two.
3. Each method decides for itself: its look, styles, shots and checks. Neither may edit the other's files.
4. What both share is changed only in the root: ideas, lanes, weights, accuracy, tone, Ved's voice, captions, number chips, posting.
5. A 3D film's log line ends with `| method: 3d`. A line without it is 2D.
6. A 3D film renders only after the owner's yes (`ved3d/docs/laptop.md`). If none is ready on a 3D day, slot a makes a 2D Short, so the channel never
   misses a day, and he is told.
7. An approved film sets the quality and proves the formula. It is never the pattern for the next one.
