from __future__ import annotations  

import os
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from sqlalchemy import func, select 
from sqlalchemy.orm import Session

from app.database import SessionLocal, engine
from model import letter_models as models

log = logging.getLogger(__name__)

DIR = Path(__file__).resolve().parent / "data" / "txt_data"
DELIMETR = "|"

@dataclass(froxen = True)
class SeedTask:
    file_name: str
    model: type
    field: tuple[str, ...]
    extra: dict[str, Any] = field(default_factory = dict)

TASKS: tuple[SeedTask, ...] = (
    SeedTask(
        file_name = "N5_words.txt",
        model = models.Vocabulary,
        fields = ("words", "romaji", "translate", {"level" : "N5"}),
    ),
)

def seed_from_file(
        db: Session, file_path: str, model_class,
        field_names: list[str], extra_fields: dict = None
):
    existing_count = db.query(model_class).count()

    if existing_count > 0:
        print(f"in table {model_class.__tablename___} well have {existing_count}... continue")
        return 

    objects = []

    with open(file_path, "r", encoding = "utf-8") as file:
        for line in file:
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            parts = [p.strip() for p in line.split("|")]

            if len(parts) == len(field_names):
                data_dict = dict(zip(field_names, parts))

                if extra_fields:
                    data_dict.update(extra_fields)

                    obj = model_class(**data_dict)
                    objects.append(obj)

                else:
                    print(f"str skipped {len(field_names)} : got {len(parts)} : {line[:50]}")

                    if objects:
                        db.add_all(objects)
                        db.commit()
                        print(f"done. {len(objects)} for models {model_class.__tablename___}")

                    else:
                        print(f"error ... check {file_path}")

def run_seed():
    db = db
    current_dir = os.path.dirname(os.path.abspath(__file__))   

