"""One-time SQLite maintenance for the Docker Desktop bind-mounted study database."""
from pathlib import Path
import datetime
import sqlite3


def configure_pages(path):
    with sqlite3.connect(path, timeout=60) as db:
        if db.execute("PRAGMA page_size").fetchone()[0] == 65536:
            return
        if db.execute("PRAGMA journal_mode").fetchone()[0] == "wal":
            raise RuntimeError("Migração requer banco em modo rollback.")
        folder = path.parent / "backups"
        folder.mkdir(exist_ok=True)
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        with sqlite3.connect(folder / f"antes-paginas-64k-{stamp}.sqlite3") as backup:
            db.backup(backup)
            if backup.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise RuntimeError("Falha na validação do backup.")
        db.execute("PRAGMA page_size=65536")
        db.execute("VACUUM")
        if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise RuntimeError("Falha na validação do banco após VACUUM.")


if __name__ == "__main__":
    configure_pages(Path(__file__).resolve().parents[1] / "dados" / "estudos.sqlite3")
