"""shorts-autopilot CLI

  python -m autopilot validate jobs/<id>/job.json
  python -m autopilot frames   jobs/<id>/job.json [--at 0.5,3.2] [--out preview/]
  python -m autopilot render   jobs/<id>/job.json [--out jobs/<id>/out]
  python -m autopilot zapier   jobs/<id>/job.json   (fields for Zapier's YouTube "Upload Video")
  python -m autopilot logline  jobs/<id>/job.json --youtube-id ID   (row for the Google Docs log)
  python -m autopilot thumbnail jobs/<id>/job.json   (long videos: 1280x720 thumbnail -> out/thumbnail.jpg)
  python -m autopilot characters
  python -m autopilot budget [--need upload|stats|docs|thumb [--ref ID]] [--add upload|stats|other --ref ID] [--bonus] [--sync TASKS]
      (Zapier task budget; --need exits 3 if the call would go over the free-plan cap;
       --bonus prints how many extra Shorts to post today from tasks that would expire at the reset;
       --spare prints calls free for optional extras (e.g. rewriting the Bible doc) before the reset;
       --sync sets the ledger to the "tasks used" number shown on Zapier's billing page)
"""
import argparse
import json
import os
import sys

from .spec import ROOT, job_style, load_characters, load_json, load_style, validate_job


def main(argv=None):
    import sys as _sys
    _a = list(_sys.argv[1:] if argv is None else argv)
    if _a and _a[0] in ("pace", "graphcheck"):            # these take their own options
        mod = __import__(f"autopilot.{_a[0]}", fromlist=["main"])
        raise SystemExit(mod.main(_a[1:]))
    ap = argparse.ArgumentParser(prog="autopilot")
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate"); v.add_argument("job")
    f = sub.add_parser("frames"); f.add_argument("job"); f.add_argument("--at"); f.add_argument("--out"); f.add_argument("--no-guides", action="store_true")
    r = sub.add_parser("render"); r.add_argument("job"); r.add_argument("--out"); r.add_argument("--workers", type=int)
    z = sub.add_parser("zapier"); z.add_argument("job")
    rp = sub.add_parser("refphoto"); rp.add_argument("action", choices=["get"]); rp.add_argument("name")
    rp.add_argument("--license", required=True); rp.add_argument("--author", required=True)
    rp.add_argument("--frame", default="polaroid"); rp.add_argument("--caption", default=""); rp.add_argument("--out", required=True)
    rp.add_argument("--job", default=None); rp.add_argument("--seed", type=int, default=0)
    mk = sub.add_parser("makeup"); mk.add_argument("--start")
    at = sub.add_parser("atlas"); at.add_argument("rest", nargs="*")
    lx = sub.add_parser("lexicon"); lx.add_argument("rest", nargs="*")
    pl = sub.add_parser("plan"); pl.add_argument("rest", nargs=argparse.REMAINDER)
    pc = sub.add_parser("pace"); pc.add_argument("rest", nargs=argparse.REMAINDER)
    gc = sub.add_parser("graphcheck"); gc.add_argument("rest", nargs=argparse.REMAINDER)
    pc = sub.add_parser("postcheck"); pc.add_argument("id", nargs="?"); pc.add_argument("--stale-reels", action="store_true")
    qa = sub.add_parser("qa"); qa.add_argument("job"); qa.add_argument("video")
    sc = sub.add_parser("schedule"); sc.add_argument("--date", default=None); sc.add_argument("--slot", default="a")
    vr = sub.add_parser("variety"); vr.add_argument("--seed", type=int, default=None)
    sy = sub.add_parser("styles"); sy.add_argument("--beats", required=True); sy.add_argument("--seed", type=int, default=None)
    lg = sub.add_parser("logline"); lg.add_argument("job"); lg.add_argument("--youtube-id", default="")
    th = sub.add_parser("thumbnail"); th.add_argument("job"); th.add_argument("--out")
    ig = sub.add_parser("instagram"); ig.add_argument("job"); ig.add_argument("--video-url"); ig.add_argument("--cover-url")
    ig.add_argument("--caption-only", action="store_true")
    ig.add_argument("--manual-window", type=float, default=0, help="minutes the owner gets to post it by hand first")
    ig.add_argument("--since", type=float, help="epoch seconds when the owner was notified (default: now)")
    sub.add_parser("characters")
    b = sub.add_parser("budget"); b.add_argument("--need"); b.add_argument("--add"); b.add_argument("--ref", default="")
    b.add_argument("--n", type=int, default=1)
    b.add_argument("--bonus", action="store_true"); b.add_argument("--spare", action="store_true"); b.add_argument("--sync", type=int)
    args = ap.parse_args(argv)

    if args.cmd == "validate":
        job = load_json(args.job)
        errs = validate_job(job, job_style(job), load_characters())
        if errs:
            print("INVALID"); [print("  -", e) for e in errs]; sys.exit(1)
        print("OK")
    elif args.cmd == "frames":
        from .render import frames
        times = [float(x) for x in args.at.split(",")] if args.at else None
        out = args.out or os.path.join(os.path.dirname(args.job), "preview")
        for p in frames(args.job, out, times, guides=not args.no_guides):
            print(p)
    elif args.cmd == "render":
        from .render import render
        out = args.out or os.path.join(os.path.dirname(args.job), "out")
        render(args.job, out, workers=args.workers)
    elif args.cmd == "zapier":
        from .publish import zapier_fields
        from .qa import passed
        job = load_json(args.job)
        if job.get("kind", "short") not in ("long", "deep-dive", "deepdive") and not args.job.rstrip("/").endswith("-L/job.json"):
            ok, why = passed(args.job)
            if not ok:                      # owner 2026-12-09: no Short goes up before its frames were checked by eye
                print("QA NOT PASSED: " + why)
                raise SystemExit(5)
        print(json.dumps(zapier_fields(job, job_style(job), args.job), indent=2, ensure_ascii=False))
    elif args.cmd == "refphoto":
        from .refphoto import get
        print(get(args.name, args.license, args.author, args.frame, args.caption, args.out, args.job, args.seed))
    elif args.cmd == "qa":
        from .qa import main as qam
        raise SystemExit(qam(args.job, args.video))
    elif args.cmd == "schedule":
        from .schedule import report
        print(report(args.date, args.slot))
    elif args.cmd == "atlas":
        from .atlas import main as am
        raise SystemExit(am(args.rest))
    elif args.cmd == "lexicon":
        from .lexicon import main as lm
        raise SystemExit(lm(args.rest))
    elif args.cmd == "plan":
        from .production import main as prm
        raise SystemExit(prm(args.rest))
    elif args.cmd == "pace":
        from .pace import main as pcm
        raise SystemExit(pcm(args.rest))
    elif args.cmd == "graphcheck":
        from .graphcheck import main as gcm
        raise SystemExit(gcm(args.rest))
    elif args.cmd == "makeup":
        from .makeup import main as mkm
        raise SystemExit(mkm(["--start", args.start] if args.start else []))
    elif args.cmd == "postcheck":
        from .postcheck import main as pcm
        raise SystemExit(pcm(["--stale-reels"] if args.stale_reels or not args.id else [args.id]))
    elif args.cmd == "styles":
        from .stylemap import report as sreport
        print(sreport([b.strip() for b in args.beats.split(",") if b.strip()], args.seed))
    elif args.cmd == "variety":
        from .variety import report
        print(report(args.seed))
    elif args.cmd == "logline":
        from .publish import log_line
        print(log_line(args.job, args.youtube_id))
    elif args.cmd == "thumbnail":
        from .render import thumbnail
        print(thumbnail(args.job, args.out))
    elif args.cmd == "instagram":
        import json as _json, os as _os
        _st = _json.load(open(_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "channel", "style.json")))
        if _st.get("instagram", {}).get("paused"):
            print("INSTAGRAM PAUSED (owner 2026-12-29: focus on YouTube): no Reel, no notification; log nothing for IG.")
            sys.exit(0)
        from .instagram import caption, manual_window, post_reel
        if args.caption_only:
            print(caption(load_json(args.job)))
        elif args.manual_window:
            manual_window(args.job, args.video_url, args.cover_url, args.manual_window, args.since)
        else:
            print(post_reel(args.job, args.video_url, args.cover_url))
    elif args.cmd == "characters":
        for cid, c in load_characters().items():
            print(f"{cid}: poses={c['poses']} voice={c['meta'].get('voice')} - {c['meta'].get('description','')}")

    elif args.cmd == "budget":
        from . import budget
        if args.add:
            budget.record(args.add, args.ref, args.n)
        if args.sync is not None:
            print(f"synced: added {budget.sync(args.sync)} calls from outside this channel")
        st = budget.status()
        span = (f"the Zapier trial (ends {st['reset']}, {st['days_left']} day(s) left)" if st["cycle_day"] == "trial"
                else f"this cycle (resets {st['reset']}, {st['days_left']} day(s) left)" if st["cycle_day"]
                else f"the last {st['window_days']} days (set zapier.cycle_day in style.json to enable bonus Shorts)")
        print(f"Zapier: {st['calls_used']} calls ({st['tasks_used']} tasks) in {span}; "
              f"cap {st['cap_calls']} calls of the {st['plan_tasks']}-task plan; {st['calls_left']} left")
        from . import queue3d as _q3          # owner 2027-01-02: a 3D film rendered overnight is delivered, not made again
        if args.need == "upload" and (args.ref or "").endswith("-a") and _q3.notice("a"):
            print(_q3.notice("a"))
        if args.bonus:
            from .makeup import check as _mk
            _sid, _why = _mk()
            if _sid:
                # owner 2026-12-20: today's regular Short is missing (its run never started or died). The bonus run makes
                # it instead of a bonus Short (skill 3c step 1), so this check never says BONUS 0 for it.
                print(f"MAKEUP {_sid}: {_why}. Make today's regular Short now with id {_sid} (skill 3c step 1), "
                      "upload it at this slot's time and tell Sujal it is the make-up. " + _q3.notice("a"))
                print("BONUS 1 (make-up)")
            else:
                from . import story as _story   # owner 2026-12-29: the story video is slot b's extra video every day it has one
                _k, _d = _story.today()
                _w, _x = _q3.due("b") if _k.endswith("3D") else ("", "")
                if _w == "DELIVER":
                    print(f"STORY {_k}: {_d}. {_q3.notice('b')} Slot c: this BONUS is slot b's, so stop quietly.")
                    print("BONUS 1 (story)")
                elif _w:
                    print(f"STORY {_w}: {_x}. Do not make a story film in this slot.")
                    print("BONUS 0")
                elif _k != "NONE":
                    print(f"STORY {_k}: {_d}. Slot b makes it by docs/story-days.md, whatever the bonus budget says; slot c: this BONUS is slot b's, so stop quietly.")
                    print("BONUS 1 (story)")
                else:
                    print(f"BONUS {budget.bonus_today(st)}")
        if args.spare:
            print(f"SPARE {budget.spare(st)}")
        if args.need == "upload" and budget.replaced_by_long(args.ref, st):
            print("SKIP: today's long video replaces the regular Short on the free plan")
            sys.exit(4)
        if args.need:
            ok = budget.allowed(args.need, st)
            if ok and args.need == "upload" and (args.ref or "").endswith("-b"):
                ok = budget.story_upload_ok(st)   # the story slot never takes an upload the daily explainer needs
                if not ok:
                    print("MANUAL: the owner uploads this story film himself (send the video, thumbnail, title, "
                          "description, tags and the exact time to publish; skill 3h manual path)")
            print(("OK: " if ok else "NO BUDGET: ") + args.need)
            if not ok:
                sys.exit(3)


if __name__ == "__main__":
    main()
