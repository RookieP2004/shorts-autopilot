# The owner's PC: ask, then render at night (owner, 2027-01-02)

"Whenever you're going for rendering of 3D one, you'll ask permission from me ... I might be doing some work and I do not want my work to be
disrupted ... mostly in the night when I'm going to sleep ... uploading should be according to the schedule."

## Before his yes
Nothing runs on his PC: no stills, no tests, no copying, no Blender scene. Script, voice, places, assets, styles, acting and all stills are
made in the cloud (`pip install bpy`, `engine/film.py ... 45 8` on single frames). Calling his Blender once to see if it answers is fine.

## Ask (the pop-up)
1. `python3 -m autopilot.queue3d prepared <film>`, commit, push. Send the storyboard sheet.
2. PushNotification: "3D video ready to render: <title>. About <h> hours on your PC. Open the chat and say go when you're done for the day."
3. Ask with AskUserQuestion: "Your 3D video <title> is ready to render on your PC. It takes about <h> hours and will make the PC slow. Start now?"
   Options: "Start now, the PC is free" / "Later tonight, I'll say go" / "Not tonight". One question for all films of that night.
4. No answer, or "later": end the turn with one line: "Say **go** in this chat when you go to sleep. Keep the PC on, plugged in, lid open, with
   Blender open." His "go" in the chat starts it, whatever the hour. Never start on silence, on a schedule, or on an older yes.
5. "Not tonight": leave the film `prepared`. That day's explainer goes out in 2D; the film is offered again on the next 3D evening.
A yes covers the films named in the question, that night only.

## After his yes
0. Read `pc-list.md` and do its open lines first.
1. `queue3d permit <film> --words "<his words>"`, commit, push.
2. Only if `night.json` does not say a render is running: ship. Zip `ved3d/engine worlds films/<film> assets atlas laptop`, copy it to `...\Moon Moves Out\` with device_commit_files, unzip into `Ved3D\`
   through Blender MCP (files over 25 MB: split).
3. Start it detached, through Blender MCP (python.exe is inside Blender's own folder: `<version>\python\bin\python.exe`):
   `subprocess.Popen([py, root+r'\laptop\night.py','--blender',bpy.app.binary_path,'--root',root,'--film',film,'--shots','0,1,1/prev,...','--yes',words],
   creationflags=0x08000000|0x00000008)`. It never renders in his open window, runs at low priority and keeps the PC awake while it works.
4. Look at the first finished shot, then check every 45-60 minutes with send_later. Progress is in `night.json`. Two films: one after the other.
5. If he says stop, or is clearly back at work: create the file `STOP` in `Ved3D`. Finished frames are kept; ask again before going on.
6. When finished: encode there (`laptop/enc.py`), stage the clips, then steps 6-8 in the cloud. Push video and thumbnail with
   `BRANCH=media3d KEEP=12 scripts/push_media.sh <file> <film>` and `<film>-thumb`; `queue3d ready <film>`; commit `jobs/<film>/job.json`
   (and `story.json` for a pilot). Do not upload to YouTube from the night run.
7. Slot a (or b for a story) delivers it that day at the usual time: `queue3d deliver <film> <slot id>`, then step 9 as always.
