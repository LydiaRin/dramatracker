from sqlalchemy import select

from store.db import SessionLocal
from store.models import Drama
from services.genres import classify

def main():
    db = SessionLocal()
    try:
        dramas = db.scalars(select(Drama).where(Drama.categories.is_(None))).all()
        for i, drama in enumerate (dramas, 1):
            try: 
                drama.categories = classify(drama)
                db.commit()
                print(f"{i}/{len(dramas)} {drama.title}: {drama.categories}")
            except Exception as e:
                db.rollback()
                print(f"Could not classify {drama.title}: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    main()