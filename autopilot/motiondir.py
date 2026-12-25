"""Use the owner's Motion Director skill directly, from his private copy, without copying it into this public repo.

Motion Director (by Pawan Joshi, @b.w.pawan) has no licence, so its text stays where the owner keeps it: a skill in
his Claude account, ~/.claude/skills/motion-director, a session upload, or MOTION_DIRECTOR_DIR. Like Cutaway
(autopilot/cutaway.py), a run reads it from there at the start of any animated build and follows it. Nothing of it
is written to the repo, a job, a commit or a log. Our own rules, in our own words, live in docs/style-skills.md 2c
and in the process model's plan critic (autopilot/process.py).

  python -m autopilot.motiondir where      prints the folder, or says it is not installed (exit 3)
"""
import glob
import os
import sys


def candidates():
    home = os.path.expanduser("~")
    c = [os.environ.get("MOTION_DIRECTOR_DIR", "")]
    c += glob.glob(os.path.join(home, ".claude", "skills", "synced", "*", "motion-director"))
    c += [os.path.join(home, ".claude", "skills", "motion-director"),
          "/mnt/user-data/uploads/motion-director", "/mnt/skills/user/motion-director"]
    c += glob.glob(os.path.join(home, ".claude", "plugins", "**", "motion-director"), recursive=True)
    return [p for p in c if p]


def where():
    for p in candidates():
        if os.path.isfile(os.path.join(p, "SKILL.md")):
            return p
    return None


def main(argv):
    if not argv or argv[0] != "where":
        print(__doc__.strip()); return 2
    p = where()
    if not p:
        print("motion director: not installed here. Save the owner's Motion Director skill to his Claude account "
              "(or set MOTION_DIRECTOR_DIR). Until then, use our own rules: docs/style-skills.md 2c and the plan critic.")
        return 3
    print(p)
    print("Read SKILL.md and reference/ from there before building any animated shot, and follow them. Do not copy "
          "their text into the repo, a job or a commit.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
