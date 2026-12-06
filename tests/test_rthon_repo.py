"""Automated verification suite for 777 RTHON (@Source_R777 Edition | Dev: @QQCQQC)."""

from __future__ import annotations

import ast
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_all_python_files_parse_cleanly() -> None:
    py_files = [p for p in REPO_ROOT.rglob("*.py") if ".venv" not in p.parts]
    assert len(py_files) >= 170, f"Expected >= 170 Python files, found {len(py_files)}"
    errors = []
    for pf in py_files:
        try:
            ast.parse(pf.read_text(encoding="utf-8"), filename=str(pf))
        except SyntaxError as exc:
            errors.append(f"{pf.relative_to(REPO_ROOT)}:{exc.lineno}: {exc.msg}")
    assert not errors, "Syntax errors found:\n" + "\n".join(errors[:20])


def test_zero_legacy_branding_or_backdoors_in_runtime_code() -> None:
    forbidden = [
        re.compile(r"zed[-_ ]?thon", re.I),
        re.compile(r"\bzthon\b", re.I),
        re.compile(r"zelz[a-z]*|zilzal", re.I),
        re.compile(r"\b1895219306\b"),
        re.compile(r"\b925972505\b"),
        re.compile(r"\b2095357462\b"),
        re.compile(r"@zzzzl1l|@ZlZZl77", re.I),
        re.compile(r"QUFBQUFGRV9vWjVYVE5fUnVaaEtOdw=="),
        re.compile(r"def checkplugins\("),
        re.compile(r"async def aexec\("),
    ]
    hits = []
    for folder in ["rthon", "Source_R777"]:
        for pf in (REPO_ROOT / folder).rglob("*.py"):
            txt = pf.read_text(encoding="utf-8", errors="replace")
            for pat in forbidden:
                m = pat.search(txt)
                if m:
                    hits.append(f"{pf.relative_to(REPO_ROOT)} matched {pat.pattern!r}: {m.group(0)!r}")
    assert not hits, "Forbidden legacy remnants found:\n" + "\n".join(hits[:25])


def test_custom_tralls_777_branding_assets_exist() -> None:
    assets = [
        "rthon/assets/logo_tralls.jpg",
        "TRalls/media/log_group.jpg",
        "TRalls/media/storage_group.jpg",
        "TRalls/media/banner_777.jpg",
        "TRalls/media/ppmsg.jpg",
        "TRalls/media/zarz.ttf",
        "rthon/helpers/styles/RThon.ttf",
    ]
    for rel in assets:
        p = REPO_ROOT / rel
        assert p.is_file() and p.stat().st_size > 1000, f"Missing or invalid asset: {rel}"


def test_exclusive_developer_id_and_channel_configured() -> None:
    startup = (REPO_ROOT / "rthon/utils/startup.py").read_text(encoding="utf-8")
    assert "DEV = 5773122107" in startup
    assert "@Source_R777" in startup
    assert "@zedthon" not in startup

    env_ex = (REPO_ROOT / ".env.example").read_text(encoding="utf-8")
    assert "OWNER_ID=5773122107" in env_ex
    assert "TELEGRAPH_SHORT_NAME=Source_R777" in env_ex


def test_safe_ast_calculator_no_exec_and_works() -> None:
    calc_src = (REPO_ROOT / "rthon/plugins/الحاسبة.py").read_text(encoding="utf-8")
    tree = ast.parse(calc_src)
    # Ensure NO Call to eval() or exec() exists in AST
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id not in ("eval", "exec"), f"Unsafe call found: {node.func.id}"

    # Extract and test safe_eval_math function directly in isolated namespace
    ns = {"ast": ast, "math": __import__("math"), "operator": __import__("operator")}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id.startswith("_"):
                    exec(compile(ast.Module(body=[node], type_ignores=[]), "<calc>", "exec"), ns)
        elif isinstance(node, ast.FunctionDef) and node.name == "safe_eval_math":
            exec(compile(ast.Module(body=[node], type_ignores=[]), "<calc>", "exec"), ns)

    fn = ns["safe_eval_math"]
    assert fn("2 + 9 * 3") == 29
    assert fn("sqrt(144) + 8") == 20.0
    for bad in ["__import__('os').system('id')", "(1).__class__.__base__.__subclasses__()", "2**5000"]:
        try:
            fn(bad)
            raise AssertionError(f"Unsafe expression was NOT blocked: {bad}")
        except ValueError:
            pass


def test_gitignore_protects_secrets() -> None:
    gi = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8")
    for req in [".env", "*.session", "*.db", "*.sqlite3", "logs/", "data/", "backups/"]:
        assert req in gi, f"Missing .gitignore rule: {req}"
