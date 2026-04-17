"""
scripts/create_admin.py
Crea un usuario administrador.
Uso interactivo: python scripts/create_admin.py
"""
import sys
import getpass
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db.session import SessionLocal
from app.models.user import User, UserRole
from app.core.security import hash_password


def main():
    db = SessionLocal()
    try:
        email     = input("Email: ").strip().lower()
        full_name = input("Nombre completo: ").strip()
        password  = getpass.getpass("Contraseña (min 8): ")

        if len(password) < 8:
            print("❌ La contraseña debe tener al menos 8 caracteres.")
            return

        if db.query(User).filter(User.email == email).first():
            print("❌ Ya existe un usuario con ese email.")
            return

        user = User(
            email           = email,
            full_name       = full_name,
            hashed_password = hash_password(password),
            role            = UserRole.ADMIN,
        )
        db.add(user); db.commit()
        print(f"✅ Admin creado: {email}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
