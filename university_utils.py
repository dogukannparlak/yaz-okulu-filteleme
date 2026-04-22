from __future__ import annotations

from typing import Any


def _normalized_text(value: Any) -> str:
    return " ".join(str(value or "").split()).casefold()


def _unique_preserve_order(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []

    for value in values:
        cleaned = str(value or "").strip()
        if not cleaned:
            continue

        key = _normalized_text(cleaned)
        if key in seen:
            continue

        seen.add(key)
        result.append(cleaned)

    return result


def _merge_veriler(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[tuple[str, str, str, str, str]] = set()
    merged: list[dict[str, Any]] = []

    for record in records:
        key = (
            str(record.get("yil", "")).strip(),
            str(record.get("kontenjan", "")).strip(),
            str(record.get("yerlesen", "")).strip(),
            str(record.get("taban_puan", "")).strip(),
            str(record.get("basari_sirasi", "")).strip(),
        )
        if key in seen:
            continue

        seen.add(key)
        merged.append(
            {
                "yil": key[0],
                "kontenjan": key[1],
                "yerlesen": key[2],
                "taban_puan": key[3],
                "basari_sirasi": key[4],
            }
        )

    return merged


def merge_universities(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, dict[str, Any]] = {}
    order: list[str] = []

    for item in rows:
        university_name = str(item.get("universite", "")).strip()
        if not university_name:
            continue

        group_key = _normalized_text(university_name)
        if group_key not in grouped:
            grouped[group_key] = {
                "universite": university_name,
                "bolum": str(item.get("bolum", "")).strip(),
                "dil": str(item.get("dil", "")).strip(),
                "kurum_turu": str(item.get("kurum_turu", "")).strip(),
                "sehirler": [],
                "fakulteler": [],
                "puan_turleri": [],
                "programlar": [],
            }
            order.append(group_key)

        group = grouped[group_key]

        sehir = str(item.get("sehir", "")).strip()
        fakulte = str(item.get("fakulte", "")).strip()
        puan_turu = str(item.get("puan_turu", "")).strip()
        veriler = item.get("veriler", []) or []

        group["sehirler"] = _unique_preserve_order([*group["sehirler"], sehir])
        group["fakulteler"] = _unique_preserve_order([*group["fakulteler"], fakulte])
        group["puan_turleri"] = _unique_preserve_order([*group["puan_turleri"], puan_turu])

        group["programlar"].append(
            {
                "sehir": sehir,
                "fakulte": fakulte,
                "puan_turu": puan_turu,
                "veriler": _merge_veriler(list(veriler)),
            }
        )

        if not group["bolum"]:
            group["bolum"] = str(item.get("bolum", "")).strip()
        if not group["dil"]:
            group["dil"] = str(item.get("dil", "")).strip()
        if not group["kurum_turu"]:
            group["kurum_turu"] = str(item.get("kurum_turu", "")).strip()

    merged_rows: list[dict[str, Any]] = []

    for group_key in order:
        group = grouped[group_key]
        sehirler = _unique_preserve_order(group["sehirler"])
        fakulteler = _unique_preserve_order(group["fakulteler"])
        puan_turleri = _unique_preserve_order(group["puan_turleri"])

        unique_programs: list[dict[str, Any]] = []
        seen_programs: set[tuple[str, str, str, tuple[tuple[str, str, str, str, str], ...]]] = set()

        for program in group["programlar"]:
            merged_program_veriler = _merge_veriler(list(program.get("veriler", [])))
            program_key = (
                _normalized_text(program.get("sehir", "")),
                _normalized_text(program.get("fakulte", "")),
                _normalized_text(program.get("puan_turu", "")),
                tuple(
                    (
                        veri["yil"],
                        veri["kontenjan"],
                        veri["yerlesen"],
                        veri["taban_puan"],
                        veri["basari_sirasi"],
                    )
                    for veri in merged_program_veriler
                ),
            )

            if program_key in seen_programs:
                continue

            seen_programs.add(program_key)
            unique_programs.append(
                {
                    "sehir": str(program.get("sehir", "")).strip(),
                    "fakulte": str(program.get("fakulte", "")).strip(),
                    "puan_turu": str(program.get("puan_turu", "")).strip(),
                    "veriler": merged_program_veriler,
                }
            )

        tum_veriler = _merge_veriler(
            [veri for program in unique_programs for veri in program.get("veriler", [])]
        )

        merged_rows.append(
            {
                "universite": group["universite"],
                "sehir": " / ".join(sehirler),
                "fakulte": " | ".join(fakulteler),
                "kurum_turu": group["kurum_turu"],
                "bolum": group["bolum"],
                "dil": group["dil"],
                "puan_turu": ", ".join(puan_turleri),
                "veriler": tum_veriler,
                "sehirler": sehirler,
                "fakulteler": fakulteler,
                "puan_turleri": puan_turleri,
                "program_sayisi": len(unique_programs),
                "programlar": unique_programs,
            }
        )

    return merged_rows

