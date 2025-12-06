from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Mapping

import pandas as pd
from sqlalchemy.orm import Session

from app.models.infrastructure import InfrastructureObject


DEFAULT_CATEGORY_ALIASES = {
    "Точки сбора мусора": "waste",
    "Промышленные объекты": "industry",
    "Реклама": "advertising",
    "Общественное питание": "catering",
    "Магазины": "shops",
    "Спортивные объекты": "sports",
    "Остановки транспорта": "transport_stop",
    "Медицинские организации": "medical",
}

def _get_value(row: Mapping[str, object], candidates: Iterable[str]) -> str | None:
    for col in candidates:
        if col in row:
            value = row[col]
            if pd.isna(value) or value in (None, ""):
                continue
            if isinstance(value, str):
                value = value.strip()
            return value  # type: ignore[return-value]
    return None


def _safe_float(value: object) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _normalize_category(sheet_name: str, aliases: Mapping[str, str]) -> str:
    if sheet_name in aliases:
        return aliases[sheet_name]
    return sheet_name.strip().lower().replace(" ", "_")


def import_excel(file_path: str | Path, db: Session, category_aliases: Mapping[str, str] | None = None) -> dict:
    """
    Импортирует все листы Excel, создавая/обновляя объекты инфраструктуры.
    Возвращает словарь с количеством обработанных строк.
    """

    aliases = {**DEFAULT_CATEGORY_ALIASES, **(category_aliases or {})}
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Excel-файл {path} не найден")

    workbook = pd.read_excel(path, sheet_name=None)

    summary: dict[str, int] = {"created": 0, "updated": 0, "skipped": 0}

    for sheet_name, df in workbook.items():
        category = _normalize_category(sheet_name, aliases)

        for _, row in df.iterrows():
            name = _get_value(row, ["name", "Name", "Название", "Объект"])
            lat = _safe_float(_get_value(row, ["latitude", "Latitude", "Широта"]))
            lon = _safe_float(_get_value(row, ["longitude", "Longitude", "Долгота"]))

            if not name or lat is None or lon is None:
                summary["skipped"] += 1
                continue

            address = _get_value(row, ["address", "Адрес"])
            description = _get_value(row, ["description", "Описание"])
            subtype = _get_value(row, ["subtype", "Подтип", "Тип"])
            form_code = _get_value(row, ["cfForm", "Form", "Код формы"])
            form_raw = _get_value(row, ["cfFormValue", "Детали", "JSON"])

            existing = (
                db.query(InfrastructureObject)
                .filter(
                    InfrastructureObject.name == name,
                    InfrastructureObject.address == (address or ""),
                    InfrastructureObject.category == category,
                )
                .first()
            )

            extra_payload = {
                k: v
                for k, v in row.items()
                if k
                not in {
                    "name",
                    "Name",
                    "Название",
                    "Объект",
                    "latitude",
                    "Latitude",
                    "Широта",
                    "longitude",
                    "Longitude",
                    "Долгота",
                    "address",
                    "Адрес",
                    "description",
                    "Описание",
                    "subtype",
                    "Подтип",
                    "Тип",
                    "cfForm",
                    "Form",
                    "Код формы",
                    "cfFormValue",
                    "Детали",
                    "JSON",
                }
            }

            payload = {
                "name": name,
                "category": category,
                "subtype": subtype,
                "address": address,
                "description": description,
                "latitude": lat,
                "longitude": lon,
                "form_code": form_code,
                "form_raw": form_raw if not isinstance(form_raw, dict) else json.dumps(form_raw, ensure_ascii=False),
                "extra_data": extra_payload or None,
                "is_verified": True,
            }

            if existing:
                for key, value in payload.items():
                    setattr(existing, key, value)
                summary["updated"] += 1
            else:
                db.add(InfrastructureObject(**payload))
                summary["created"] += 1

    db.commit()
    return summary
