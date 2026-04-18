"""ChatRel CLI.

Subcommands:
  chatrel sample      # generate synthetic demo chat
  chatrel analyze     # run all analyzers + render all reports
  chatrel depth       # just the depth analyzer + report
  chatrel attachment  # attachment + forecast + gottman report
  chatrel conflict    # conflict-repair report
  chatrel external    # external resilience report
  chatrel memory      # memory book
  chatrel portal      # rebuild portal from existing metrics
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from chatrel import load_chat
from chatrel.schema import Chat


def _load(path: Path) -> Chat:
    if not path.exists():
        print(f"error: chat file not found: {path}", file=sys.stderr)
        sys.exit(2)
    return load_chat(path)


def cmd_sample(args: argparse.Namespace) -> None:
    from chatrel.synth import generate_synthetic_chat
    chat = generate_synthetic_chat(
        seed=args.seed, days=args.days,
        me_name=args.me, partner_name=args.partner,
    )
    out = args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps(chat.to_dict(), ensure_ascii=False), encoding="utf-8",
    )
    print(f"wrote {len(chat)} synthetic messages -> {out}")


def cmd_depth(args: argparse.Namespace) -> None:
    from chatrel.analyzers.depth import analyze_depth
    from chatrel.renderers.depth import render_depth_report
    chat = _load(args.chat)
    baselines = [load_chat(p) for p in (args.baseline or [])]
    m = analyze_depth(chat, baseline_chats=baselines, output_dir=args.out)
    if not args.no_html:
        path = Path(args.out) / "depth_report.html"
        render_depth_report(m, path, me_name=chat.me_name, partner_name=chat.partner_name)
        print(f"report -> {path}")


def cmd_attachment(args: argparse.Namespace) -> None:
    from chatrel.analyzers.depth import analyze_depth
    from chatrel.analyzers.attachment import analyze_attachment_forecast
    from chatrel.renderers.attachment import render_attachment_report
    chat = _load(args.chat)
    out = Path(args.out)
    dm_path = out / "depth_metrics.json"
    if dm_path.exists():
        dm = json.loads(dm_path.read_text(encoding="utf-8"))
    else:
        dm = analyze_depth(chat, output_dir=out)
    af = analyze_attachment_forecast(chat, depth_metrics=dm, output_dir=out)
    if not args.no_html:
        path = out / "attachment_forecast_report.html"
        render_attachment_report(af, dm, path,
                                   me_name=chat.me_name, partner_name=chat.partner_name)
        print(f"report -> {path}")


def cmd_conflict(args: argparse.Namespace) -> None:
    from chatrel.analyzers.conflict import analyze_conflict
    from chatrel.renderers.conflict import render_conflict_report
    chat = _load(args.chat)
    result = analyze_conflict(chat, output_dir=args.out)
    if not args.no_html:
        path = Path(args.out) / "conflict_report.html"
        render_conflict_report(result, path,
                                 me_name=chat.me_name, partner_name=chat.partner_name)
        print(f"report -> {path}")


def cmd_external(args: argparse.Namespace) -> None:
    from chatrel.analyzers.external import analyze_external
    from chatrel.renderers.external import render_external_report
    chat = _load(args.chat)
    result = analyze_external(chat, output_dir=args.out)
    if not args.no_html:
        path = Path(args.out) / "resilience_report.html"
        render_external_report(result, path,
                                 me_name=chat.me_name, partner_name=chat.partner_name)
        print(f"report -> {path}")


def cmd_memory(args: argparse.Namespace) -> None:
    from chatrel.analyzers.depth import analyze_depth
    from chatrel.analyzers.memory import analyze_memory
    from chatrel.renderers.memory import render_memory_book
    chat = _load(args.chat)
    out = Path(args.out)
    dm_path = out / "depth_metrics.json"
    if dm_path.exists():
        dm = json.loads(dm_path.read_text(encoding="utf-8"))
    else:
        dm = analyze_depth(chat, output_dir=out)
    data = analyze_memory(chat, depth_metrics=dm, output_dir=out)
    if not args.no_html:
        path = out / "memory_book.html"
        render_memory_book(data, path,
                             me_name=chat.me_name, partner_name=chat.partner_name)
        print(f"report -> {path}")


def cmd_portal(args: argparse.Namespace) -> None:
    from chatrel.renderers.portal import render_portal
    out = Path(args.out)
    def _maybe(name):
        p = out / name
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
    dm = _maybe("depth_metrics.json")
    if dm is None:
        print("error: depth_metrics.json not found in output dir — run `chatrel depth` first",
               file=sys.stderr)
        sys.exit(2)
    af = _maybe("attachment_forecast.json")
    cf = _maybe("conflict_events.json")
    rs = _maybe("resilience_metrics.json")
    path = out / "index.html"
    render_portal(dm, af, cf, rs, path,
                   me_name=dm.get("me_name", "Me"),
                   partner_name=dm.get("display", "Partner"))
    print(f"portal -> {path}")


def cmd_analyze(args: argparse.Namespace) -> None:
    """Run the full pipeline."""
    chat = _load(args.chat)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    me, pa = chat.me_name, chat.partner_name

    from chatrel.analyzers.depth import analyze_depth
    from chatrel.analyzers.attachment import analyze_attachment_forecast
    from chatrel.analyzers.conflict import analyze_conflict
    from chatrel.analyzers.external import analyze_external
    from chatrel.analyzers.memory import analyze_memory
    from chatrel.renderers.depth import render_depth_report
    from chatrel.renderers.attachment import render_attachment_report
    from chatrel.renderers.conflict import render_conflict_report
    from chatrel.renderers.external import render_external_report
    from chatrel.renderers.memory import render_memory_book
    from chatrel.renderers.portal import render_portal

    baselines = [load_chat(p) for p in (args.baseline or [])]

    print(f"[1/6] depth ({len(chat)} msgs)...")
    dm = analyze_depth(chat, baseline_chats=baselines, output_dir=out)
    print(f"[2/6] attachment + forecast + gottman...")
    af = analyze_attachment_forecast(chat, depth_metrics=dm, output_dir=out)
    print(f"[3/6] conflict...")
    cf = analyze_conflict(chat, output_dir=out)
    print(f"[4/6] external resilience...")
    rs = analyze_external(chat, output_dir=out)
    print(f"[5/6] memory book...")
    mb = analyze_memory(chat, depth_metrics=dm, output_dir=out)

    if not args.no_html:
        print("[6/6] rendering HTML reports...")
        render_depth_report(dm, out / "depth_report.html", me_name=me, partner_name=pa)
        render_attachment_report(af, dm, out / "attachment_forecast_report.html", me_name=me, partner_name=pa)
        render_conflict_report(cf, out / "conflict_report.html", me_name=me, partner_name=pa)
        render_external_report(rs, out / "resilience_report.html", me_name=me, partner_name=pa)
        render_memory_book(mb, out / "memory_book.html", me_name=me, partner_name=pa)
        render_portal(dm, af, cf, rs, out / "index.html", me_name=me, partner_name=pa)
        print(f"\nDone. Open: {out / 'index.html'}")
    else:
        print("\nMetrics written (no HTML).")


def main() -> None:
    ap = argparse.ArgumentParser(
        prog="chatrel",
        description="Apply psychology frameworks to a chat history with a partner. Local & private.",
    )
    sub = ap.add_subparsers(dest="command", required=True)

    # sample
    sp = sub.add_parser("sample", help="Generate synthetic demo chat.")
    sp.add_argument("--out", type=Path, default=Path("sample_data/synthetic_couple.json"))
    sp.add_argument("--seed", type=int, default=42)
    sp.add_argument("--days", type=int, default=90)
    sp.add_argument("--me", default="Alex")
    sp.add_argument("--partner", default="Sam")
    sp.set_defaults(func=cmd_sample)

    for name, fn, help_s in [
        ("analyze", cmd_analyze, "Run all analyzers + render all reports."),
        ("depth", cmd_depth, "Depth / intimacy-progression analyzer."),
        ("attachment", cmd_attachment, "Attachment + forecast + gottman."),
        ("conflict", cmd_conflict, "Conflict-repair events."),
        ("external", cmd_external, "External threat / resilience."),
        ("memory", cmd_memory, "Memory book highlights."),
    ]:
        sp = sub.add_parser(name, help=help_s)
        sp.add_argument("chat", type=Path, help="Input chat JSON.")
        sp.add_argument("--out", type=Path, default=Path("./output"),
                        help="Output directory for metrics + HTML.")
        sp.add_argument("--no-html", action="store_true", help="Skip HTML rendering.")
        if name in {"depth", "analyze"}:
            sp.add_argument("--baseline", type=Path, nargs="*", default=None,
                            help="Baseline chat JSON(s) for private-lexicon detection.")
        sp.set_defaults(func=fn)

    # portal
    sp = sub.add_parser("portal", help="Rebuild portal from existing metrics.")
    sp.add_argument("--out", type=Path, default=Path("./output"))
    sp.set_defaults(func=cmd_portal)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
