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
| Status | live, daily | experimental; films go to the owner, not to YouTube |

**Choosing.** `python3 -m autopilot.method` says which one today is. `python3 -m autopilot.method plan 2027-01-05 3d` plans a day; a weekday
or `default` works too. Nothing planned means 2D.

**Rules**
1. Run the root first. The topic is picked before the method is looked at, so a good idea is never lost to a technique.
2. Then follow the chosen method from its own step 1 to its step 9. Never mix steps of the two.
3. Each method decides for itself: its look, styles, shots and checks. Neither may edit the other's files.
4. What both share is changed only in the root: ideas, lanes, weights, accuracy, tone, Ved's voice, captions, number chips, posting.
5. A 3D film's log line ends with `| method: 3d`. A line without it is 2D.
6. If a day is planned as 3D and the owner's Blender does not answer, a daily slot is made in 2D so the channel never misses a day, and he is told.
