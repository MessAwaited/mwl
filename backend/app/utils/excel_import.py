import pandas as pd
from sqlalchemy.orm import Session

from app.models.infrastructure import InfrastructureObject

SHEET_CATEGORY_MAP = {
    "Точки сбора мусора": "waste",
    "Промышленные предприятия": "industry",
    "Реклама": "advertising",
    "Предприятия общественного питан": "catering",
    "Магазины": "shops",
    "Спортивные объекты": "sports",
    "Остановки общественного транспо": "transport_stop",
    "Медицинские организации": "medical",
}


def import_from_excel(path: str, db: Session) -> int:
    xls = pd.ExcelFile(path)
    inserted = 0

    for sheet in xls.sheet_names:
        if sheet not in SHEET_CATEGORY_MAP:
            continue

        df = pd.read_excel(xls, sheet_name=sheet)
        category = SHEET_CATEGORY_MAP[sheet]

        for _, row in df.iterrows():
            lat = row.get("cfLatitude")
            lon = row.get("cfLongitude")
            if pd.isna(lat) or pd.isna(lon):
                continue

            name = str(row.get("cfType") or "").strip() or f"{category} object"
            address = str(row.get("cfAddress") or "").strip() or None
            form_code = str(row.get("cfForm") or "").strip() or None
            form_raw = str(row.get("cfFormValue") or "").strip() or None

            subtype = None
            # если у тебя в xlsx есть доп. колонка с типом, можно её сюда маппить
            for col in df.columns:
                if "Unnamed" in str(col):
                    val = row.get(col)
                    if isinstance(val, str) and val.strip():
                        subtype = val.strip()
                        break

            obj = InfrastructureObject(
                name=name,
                category=category,
                subtype=subtype,
                address=address,
                description=None,
                latitude=float(lat),
                longitude=float(lon),
                form_code=form_code,
                form_raw=form_raw,
                is_verified=True,
            )
            db.add(obj)
            inserted += 1

    db.commit()
    return inserted
