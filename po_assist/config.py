"""Chemins par défaut, surchargeables par variables d'environnement (utilisées par les tests).

L'application travaille sur une copie de l'espace Linear (data/workspace/linear.db), créée au premier lancement
depuis la base versionnée data/linear.db : une démo (rattacher, créer des issues) ne modifie jamais le dépôt.
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEED_LINEAR = ROOT / "data" / "linear.db"
WORKSPACE = ROOT / "data" / "workspace"


def linear_db() -> Path:
    if "PO_LINEAR_DB" in os.environ:
        return Path(os.environ["PO_LINEAR_DB"])
    path = WORKSPACE / "linear.db"
    if not path.exists():
        WORKSPACE.mkdir(parents=True, exist_ok=True)
        shutil.copy(SEED_LINEAR, path)
    return path


def assist_db() -> Path:
    return Path(os.environ.get("PO_ASSIST_DB", WORKSPACE / "po_assist.db"))


def settings_path() -> Path:
    """Réglages de l'application : hors de po_assist.db, pour survivre à « Réinitialiser »."""
    return Path(os.environ.get("PO_SETTINGS_FILE", WORKSPACE / "settings.json"))


def demo_dir() -> Path:
    return Path(os.environ.get("PO_DEMO_DIR", ROOT / "handoff" / "demo"))


def handoff_dir() -> Path:
    return Path(os.environ.get("PO_HANDOFF_DIR", ROOT / "handoff"))


def reset_workspace() -> None:
    """Repart de l'état initial : copie neuve de Linear, base de travail vide.

    Les fichiers d'échange déjà rangés (done/, problems/) restent. Ceux encore dans to-do/ sont mis de côté dans
    problems/ : la base neuve ne connaît plus leurs exports, l'import les refuserait (« export inconnu »).
    """
    for p in (WORKSPACE / "linear.db", WORKSPACE / "po_assist.db"):
        p.unlink(missing_ok=True)
    linear_db()
    _set_aside_pending_handoffs()


def _set_aside_pending_handoffs() -> None:
    todo, problems = handoff_dir() / "to-do", handoff_dir() / "problems"
    pending = sorted(f for f in todo.glob("*.json")) if todo.exists() else []
    if not pending:
        return
    problems.mkdir(parents=True, exist_ok=True)
    for f in pending:
        shutil.move(str(f), problems / f.name)
        if f.name.endswith(".results.json"):
            (problems / f"{f.name[:-len('.json')]}.txt").write_text(
                "Mis de côté par « Réinitialiser » : l'export n'existe plus dans la base de travail.\n", encoding="utf-8")
