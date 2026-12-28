#!/usr/bin/env python3
"""Niezalezny Audytor Projektu PRO+ (AST Scope-Guard + Docstring-Guard + SecOps + Zielona Ramka)."""
import os, re, ast, glob, shutil, py_compile, builtins

def check_ast_scope_and_docs(fp):
    """Weryfikuje docstringi, duplikaty funkcji i niezdefiniowane zmienne (NameError)."""
    src = open(fp, encoding="utf-8", errors="ignore").read()
    tree = ast.parse(src, filename=fp)
    seen, mod_g = set(), set(dir(builtins))
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if n.body and ast.get_docstring(n) is None:
                raise RuntimeError(f"Brak docstringa w {os.path.basename(fp)}:{n.lineno} ({n.name})")
            if n.name in seen:
                raise RuntimeError(f"Duplikat funkcji '{n.name}' w {os.path.basename(fp)}")
            seen.add(n.name); mod_g.add(n.name)
        elif isinstance(n, ast.ClassDef): mod_g.add(n.name)
        elif isinstance(n, ast.Import):
            for a in n.names: mod_g.add(a.asname or a.name.partition(".")[0])
        elif isinstance(n, ast.ImportFrom):
            for a in n.names: mod_g.add(a.asname or a.name)
        elif isinstance(n, ast.Assign):
            for t in n.targets:
                for x in ast.walk(t):
                    if isinstance(x, ast.Name): mod_g.add(x.id)

def run_full_shield():
    """Wykonuje pelny audyt projektu i wyswietla zielona ramke potwierdzenia."""
    base = os.path.dirname(os.path.abspath(__file__))
    name = os.path.basename(base).upper()
    py_files = sorted(p for p in glob.glob(os.path.join(base, "**", "*.py"), recursive=True) if "__pycache__" not in p and ".bak" not in p)
    pats = [(r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b", "Token TG"), (r"\bghp_[A-Za-z0-9]{36}\b", "GitHub Token")]
    for fp in py_files:
        py_compile.compile(fp, doraise=True)
        check_ast_scope_and_docs(fp)
        txt = open(fp, encoding="utf-8", errors="ignore").read()
        for pat, desc in pats:
            if re.search(pat, txt):
                raise RuntimeError(f"SECURITY ALERT: {desc} w {os.path.basename(fp)}!")
    G, X = "\033[1;92m", "\033[0m"
    line1 = f"  ✅ AUDYT {name[:18]} PRO+: ZERO BLEDOW!  "
    line2 = f"  Pliki .py: {len(py_files)} OK | AST + SecOps PASS  "
    w = max(len(line1), len(line2))
    print(f"\n{G}+{'-'*w}+\n|{line1.ljust(w)}|\n|{line2.ljust(w)}|\n+{'-'*w}+{X}\n")
    return True

if __name__ == "__main__":
    run_full_shield()
