"""A small pop-up on the owner's PC: "the 3D video is waiting" (owner, 2027-01-02: "notification and popup should be on pc").
Send this file's text through Blender MCP with TITLE and HOURS set first. It is only a reminder: it renders nothing, needs no answer, closes
itself after 50 minutes, and its OK button is NOT a yes. The yes is given in the chat."""
import base64
import subprocess


def popup(title, hours, run=True):
    clean = lambda s: "".join(c for c in str(s) if c.isalnum() or c in " .,?!-")[:90]
    text = f"{clean(title)} is ready to render. It takes about {clean(hours)} hours." + "`n`nFree to leave the PC on? Open the Claude app, go to the 3D night prep chat and click Go." + "`n`nNot tonight? Just close this."
    ps = f'(New-Object -ComObject WScript.Shell).Popup("{text}",3000,"Professor Ved 3D",4160)'        # 4160 = on top of other windows + info icon
    cmd = ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-EncodedCommand", base64.b64encode(ps.encode("utf-16-le")).decode()]
    return subprocess.Popen(cmd, creationflags=0x08000000) if run else ps


if "TITLE" in globals():
    popup(TITLE, HOURS)                     # noqa: F821
    result = {"popup": "shown"}
