# The owner's PC: ask, then render at night (owner, 2027-01-02)

"Whenever you're going for rendering of 3D one, you'll ask permission from me ... I might be doing some work and I do not want my work to be
disrupted ... mostly in the night when I'm going to sleep ... uploading should be according to the schedule."

**The folder:** `D:\Moon Moves Out` (engine, characters, places and frames in `D:\Moon Moves Out\Ved3D`; that is `--root`). The owner moved it there on
2027-01-02 and it stays there. The old place in C:\...\Videos no longer exists: never look for it or make it again.

## Before his yes
Nothing runs on his PC: no stills, no tests, no copying, no Blender scene, except the small reminder pop-up he asked for. Script, voice, places, assets, styles, acting and all stills are
made in the cloud (`pip install bpy`, `engine/film.py ... 45 8` on single frames). Calling his Blender once to see if it answers is fine.

## Ask (the pop-up)
1. `python3 -m autopilot.queue3d prepared <film>`, commit, push. Send the storyboard sheet.
2. Show him the question in the chat with **clickable buttons** that do not block the chat: a small widget (show_widget, `sendPrompt`) with the
   film's name, the hours, and two buttons: "Go, the PC is free" (sends "Go, start rendering <title> now") and "Not tonight" (sends "Not
   tonight"). No widget tool: ask in plain words, he types go. Do not use AskUserQuestion here: an open question holds up the reminders.
3. At the same moment: PushNotification, and the pop-up on his PC (`laptop/remind.py` through Blender MCP; `TITLE` and `HOURS` first). If Blender
   is closed the pop-up cannot show: say so in the chat in one line.
4. **Night reminders (owner, 2027-01-02: "near 11, 12, 1, 2, and I will click go whenever I think is good").** Set four with send_later for
   23:00, 00:00, 01:00 and 02:00 IST (skip times already past), then end the turn. Each one: run `queue3d status`; if the film is still `prepared`
   and he has not answered, do 2 and 3 again in one short message that also says: keep the PC on, plugged in, lid open, Blender open. Nothing else.
   Once he says go or not tonight, cancel the rest (or let them end silently). After 02:00 no more reminders that night.
5. Only his click or his words in the chat are a yes. Closing the PC pop-up, silence, a schedule or an older yes are not.
6. "Not tonight" or no answer: leave the film `prepared`. That day's explainer goes out in 2D; the film is offered again on the next 3D evening.
A yes covers the films named in the question, that night only.

## After his yes
0. Read `pc-list.md` and do its open lines first.
1. `queue3d permit <film> --words "<his words>"`, commit, push.
2. Only if `night.json` does not say a render is running: ship. Zip `ved3d/engine worlds films/<film> assets atlas laptop`, copy it to `D:\Moon Moves Out\` with device_commit_files, unzip into `Ved3D\`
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
