"""Prints the engine arguments Strata's serve/server.py (0.2.26 source) would start a config with, without starting anything.
Usage: <strata python> -I check_args.py <config.json>"""
import json, os, sys
from pathlib import Path
cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
term = Path(cfg["cwd"])
sys.path[:0] = [str(term), str(term / "serve")]
os.chdir(term)
import server  # noqa: E402
print(" ".join(server.engine_args(cfg, cfg["exe"])))
