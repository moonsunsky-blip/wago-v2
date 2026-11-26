from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import SessionLocal, engine
from model import letter_models as models

models.Vocabulary.__table__.drop(bind = engine)

log = logging.getLogger(__name__)

DATA_DIR = Path(__file__).resolve().parent / "data" / "txt_data"
DELIMITER = "|"


@dataclass(frozen=True)
class SeedTask:
    file_name: str
    model: type
    fields: tuple[str, ...]
    extra: dict[str, Any] = field(default_factory=dict)


TASKS: tuple[SeedTask, ...] = (
    SeedTask(
        file_name="N5_words.txt",
        model=models.Vocabulary,
        fields=("words", "romaji", "translate"),
        extra = {"level" : "N5"},
    ),
)


def parse_file(path: Path, fields: tuple[str, ...]) -> list[dict[str, str]]:
    """ `a | b | c`.  `|` ."""
    rows: list[dict[str, str]] = []
    skipped = 0

    with path.open(encoding="utf-8-sig") as f:
        for lineno, raw in enumerate(f, start=1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue

            parts = [p.strip() for p in line.split(DELIMITER, maxsplit=len(fields) - 1)]
            if len(parts) != len(fields):
                skipped += 1
                log.warning(
                    "%s:%d: ожидалось %d полей, получено %d: %.50s",
                    path.name, lineno, len(fields), len(parts), line,
                )
                continue

            rows.append(dict(zip(fields, parts)))

    if skipped:
        log.warning("%s: пропущено строк: %d", path.name, skipped)
    return rows


def seed(db: Session, task: SeedTask) -> int:
    table = task.model.__tablename__

    if db.scalar(select(func.count()).select_from(task.model)):
        log.info("Таблица %s уже заполнена, пропускаю", table)
        return 0

    path = DATA_DIR / task.file_name
    if not path.is_file():
        raise FileNotFoundError(f"Нет файла данных: {path}")

    rows = parse_file(path, task.fields)
    if not rows:
        raise ValueError(f"{path.name}: не найдено ни одной валидной строки")

    db.add_all(task.model(**row, **task.extra) for row in rows)
    log.info("%s: подготовлено %d записей", table, len(rows))
    return len(rows)


def run_seed() -> None:
    models.Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:  
        try:
            total = sum(seed(db, task) for task in TASKS)
            db.commit()  
        except Exception:
            db.rollback()
            log.exception("Сидинг не удался, изменения откатаны")
            raise
    log.info("Готово, добавлено записей: %d", total)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    run_seed()


if __name__ == "__main__":
    main()