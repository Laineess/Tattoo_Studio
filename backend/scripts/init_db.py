"""
scripts/init_db.py
Crea todas las tablas en MySQL.
Uso: python scripts/init_db.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db.session import engine
from app.models import Base  # importa todos los modelos


def main():
    print("→ Creando tablas en MySQL...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tablas creadas correctamente.")


if __name__ == "__main__":
    main()
