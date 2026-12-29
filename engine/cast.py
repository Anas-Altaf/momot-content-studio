"""Find and build personas. A persona is a folder in characters/ with character.json and model.py."""
import importlib.util, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
def info(name): return json.loads((ROOT / "characters" / name / "character.json").read_text())
def names(): return sorted(p.parent.name for p in (ROOT / "characters").glob("*/character.json"))
def build(name, look="model"):
    """look is "model" for the storybook style or "film" for the film-quality style, if the persona has one."""
    f = ROOT / "characters" / name / f"{look}.py"
    if not f.exists(): raise SystemExit(f"{name} has no '{look}' look yet: {f.relative_to(ROOT)} is missing")
    s = importlib.util.spec_from_file_location(f"persona_{name}", f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); c = m.Model(); c.info = info(name); return c
