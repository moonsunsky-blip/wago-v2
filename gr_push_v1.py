import os
import model.letter_models as models

from sqlalchemy.orm import Session

from app.database import engine, SessionLocal

models.Base.metadata.create_all(bind = engine)

db = SessionLocal()

MAPP = [
    "grammar_n5.txt",
    models.Grammar,
    ["title", "category", "structure", "meaning", "explanation"]
]

def seed_from_file(
        db:Session, file_path: str, model_class,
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

    try:
        for file_name, model_class, field_names, extra_fields in MAPP:
            file_path = os.path.join(current_dir, "data", file_name)

            if os.path.exists(file_path):
                seed_from_file(
                    db =db,
                    file_path = file_path,
                    model_class = model_class,
                    field_names = field_names,
                    extra_fields = extra_fields
                )
            else:
                print(f"file {file_name} not found ...")

            print("base done .")

    except Exception as e:
        db.rollback()
        print(f"error : {e}")
    finally:
        db.close()

if __name__ == "__main__":
    run_seed()

    db = SessionLocal()
    count = db.query(models.Grammar).count()
    print(f"in Grammar table {count} session")
    db.close