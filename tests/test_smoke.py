"""End-to-end smoke test: synthetic data -> all analyzers -> all renderers."""
from __future__ import annotations

import json
from pathlib import Path

from chatrel.schema import load_chat
from chatrel.synth import generate_synthetic_chat


def test_synth_has_all_signal_types(tmp_path: Path) -> None:
    chat = generate_synthetic_chat(seed=42, days=90)
    chat_file = tmp_path / "chat.json"
    chat_file.write_text(
        json.dumps(chat.to_dict(), ensure_ascii=False), encoding="utf-8",
    )
    loaded = load_chat(chat_file)
    assert len(loaded) > 500
    assert any(m.text for m in loaded.messages)
    # All three roles of attachment signals should appear at least once
    all_text = " ".join(m.text for m in loaded.messages)
    assert "爱你" in all_text
    assert "晚安" in all_text
    assert "对不起" in all_text
    assert "前任" in all_text  # ex mention


def test_full_pipeline(tmp_path: Path) -> None:
    from chatrel.analyzers.depth import analyze_depth
    from chatrel.analyzers.attachment import analyze_attachment_forecast
    from chatrel.analyzers.conflict import analyze_conflict
    from chatrel.analyzers.external import analyze_external
    from chatrel.analyzers.memory import analyze_memory

    chat = generate_synthetic_chat(seed=42, days=90)
    out = tmp_path / "output"

    dm = analyze_depth(chat, output_dir=out)
    assert "depth_ts" in dm
    assert dm["depth_ts"]["ids"]
    assert len(dm["depth_ts"]["weeks"]) >= 8

    af = analyze_attachment_forecast(chat, depth_metrics=dm, output_dir=out)
    assert "attachment" in af
    assert af["attachment"]["classification"]["me"]["style"] in {
        "secure", "anxious", "avoidant", "fearful",
    }
    assert "forecast" in af

    cf = analyze_conflict(chat, output_dir=out)
    # Synthetic chat has at least one scripted conflict
    assert cf["stats"].get("n_events", 0) >= 1

    rs = analyze_external(chat, output_dir=out)
    assert rs["metrics"]["threat_exposure"]["total"] >= 1

    mb = analyze_memory(chat, depth_metrics=dm, output_dir=out)
    assert mb["chapters"]["sweet"]


def test_renderers_produce_html(tmp_path: Path) -> None:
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

    chat = generate_synthetic_chat(seed=42, days=90)
    out = tmp_path / "output"
    dm = analyze_depth(chat, output_dir=out)
    af = analyze_attachment_forecast(chat, depth_metrics=dm, output_dir=out)
    cf = analyze_conflict(chat, output_dir=out)
    rs = analyze_external(chat, output_dir=out)
    mb = analyze_memory(chat, depth_metrics=dm, output_dir=out)

    paths = [
        render_depth_report(dm, out / "depth_report.html"),
        render_attachment_report(af, dm, out / "attachment_forecast_report.html"),
        render_conflict_report(cf, out / "conflict_report.html"),
        render_external_report(rs, out / "resilience_report.html"),
        render_memory_book(mb, out / "memory_book.html"),
        render_portal(dm, af, cf, rs, out / "index.html"),
    ]
    for p in paths:
        assert p.exists()
        content = p.read_text(encoding="utf-8")
        assert content.startswith("<!doctype html>") or content.startswith("<!DOCTYPE html>")
        assert "<html" in content
