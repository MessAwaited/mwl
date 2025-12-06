import argparse
from getpass import getpass
from pathlib import Path

from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models.user import User
from app.utils.import_excel import import_excel
from app.utils.security import hash_password


def run_import(path: str) -> dict:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        return import_excel(path, db)


def main() -> None:
    parser = argparse.ArgumentParser(description="Утилиты MWL")
    subparsers = parser.add_subparsers(dest="command")

    import_parser = subparsers.add_parser(
        "import-excel", help="Импорт объектов из Excel (все листы)"
    )
    import_parser.add_argument(
        "--file",
        type=Path,
        default=Path("data/raw/To4ki.xlsx"),
        help="Путь к Excel-файлу с листами объектов",
    )

    superuser_parser = subparsers.add_parser(
        "create-superuser", help="Создать администратора (email + пароль)"
    )
    superuser_parser.add_argument("email", type=str, help="Email администратора")
    superuser_parser.add_argument(
        "--password",
        dest="password",
        type=str,
        default=None,
        help="Пароль (если не указан, будет запрошен интерактивно)",
    )
    superuser_parser.add_argument(
        "--full-name", dest="full_name", type=str, default=None, help="Имя администратора"
    )

    args = parser.parse_args()

    if args.command == "import-excel":
        summary = run_import(str(args.file))
        print(
            f"Импорт завершён: создано {summary['created']}, "
            f"обновлено {summary['updated']}, пропущено {summary['skipped']}"
        )
    elif args.command == "create-superuser":
        password = args.password or getpass("Введите пароль: ")
        Base.metadata.create_all(bind=engine)
        with SessionLocal() as db:
            existing = db.query(User).filter(User.email == args.email).first()
            if existing:
                print("Пользователь уже существует, обновляю до администратора…")
                existing.is_superuser = True
                db.add(existing)
                db.commit()
                return

            user = User(
                email=args.email,
                full_name=args.full_name,
                hashed_password=hash_password(password),
                is_active=True,
                is_superuser=True,
            )
            db.add(user)
            db.commit()
            print(f"Создан администратор {args.email}")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
