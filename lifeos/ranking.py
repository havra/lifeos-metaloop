def score(sig, cfg):
    w = cfg["weights"]; sw = cfg["source_weights"].get(sig["source"], 1.0)
    rel = 1.0 if sig.get("person") else 0.0
    raw = (w["urgency"] * sig.get("urgency", 0) + w["impact"] * sig.get("impact", 0)
           + w["relationship"] * rel * 0.5 - w["effort_penalty"] * (sig.get("effort", 3) - 1) / 4)
    return round(raw * sw, 4)

def rank(signals, cfg):
    out = []
    for s in signals:
        o = dict(s); o["score"] = score(s, cfg); o["id"] = f'{s["source"]}:{s["id"]}'
        out.append(o)
    out.sort(key=lambda o: o["score"], reverse=True)
    return out[: cfg.get("top_n", 10)]
