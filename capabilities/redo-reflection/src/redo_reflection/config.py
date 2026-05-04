from __future__ import annotations

from pathlib import Path

DEFAULT_CONFIG = {
    "source": "hermes",
    "profile": "default",
    "days": 1,
    "max_suggestions": 3,
    "output_dir": "outputs",
    "min_score": 40,
    "max_snippet_chars": 180,
}


def load_simple_config(path: str | None) -> dict:
    if not path:
        return dict(DEFAULT_CONFIG)
    p = Path(path).expanduser()
    if not p.exists():
        raise FileNotFoundError(str(p))
    text = p.read_text(encoding="utf-8", errors="ignore")
    try:
        import yaml  # type: ignore
        data = yaml.safe_load(text) or {}
        cfg = dict(DEFAULT_CONFIG)
        # Flatten common nested values for v0.
        cfg.update({k: v for k, v in data.items() if not isinstance(v, dict)})
        if isinstance(data.get("privacy"), dict):
            if "max_snippet_chars" in data["privacy"]:
                cfg["max_snippet_chars"] = data["privacy"]["max_snippet_chars"]
        if isinstance(data.get("thresholds"), dict):
            if "min_score" in data["thresholds"]:
                cfg["min_score"] = data["thresholds"]["min_score"]
        return cfg
    except Exception:
        cfg = dict(DEFAULT_CONFIG)
        for line in text.splitlines():
            line=line.strip()
            if not line or line.startswith('#') or ':' not in line:
                continue
            k, v = line.split(':', 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k in cfg:
                if isinstance(cfg[k], int):
                    try: v=int(v)
                    except Exception: pass
                cfg[k]=v
        return cfg
