#!/usr/bin/env python3
"""
Generic deduplication, normalization, checkpoint writer, and CSV validator
for the maps-instagram-lead-prospector skill.

Standard library only (Python 3.8+). Zero hardcoded locations or lead lists.
"""
import argparse
import csv
import json
import os
import re
import sys
import unicodedata
from collections import Counter

COLUMNS = [
    "empresa",
    "nicho",
    "cidade",
    "categoria_maps",
    "nota_google",
    "avaliacoes_google",
    "telefone_maps",
    "site",
    "instagram",
    "nome_perfil",
    "bio",
    "seguidores",
    "posts",
    "whatsapp_bio",
    "post1_data",
    "post1_legenda",
    "post2_data",
    "post2_legenda",
    "post3_data",
    "post3_legenda",
    "triagem",
    "observacao",
]

VALID_TRIAGEM = {
    "ok",
    "pouco_ativo",
    "parado",
    "privado",
    "nao_existe",
    "fora_da_regiao",
    "pessoal",
    "grande",
}

LEGAL_SUFFIXES = {"ltda", "eireli", "me", "epp", "sa", "s/a", "inc", "llc", "corp"}


def norm_insta(val: str) -> str:
    if not val:
        return ""
    val = str(val).strip().lower()
    val = re.sub(r"^https?://(www\.)?instagram\.com/", "", val)
    val = val.split("?")[0].strip("/").lstrip("@").strip()
    return val


def norm_phone(val: str, country_code: str = "55") -> str:
    if not val:
        return ""
    digits = re.sub(r"\D+", "", str(val))
    if not digits:
        return ""
    if country_code == "55" and len(digits) in (10, 11) and not digits.startswith("55"):
        digits = "55" + digits
    elif country_code and len(digits) <= 10 and not digits.startswith(country_code):
        digits = country_code + digits
    return digits


def phone_variants(val: str, country_code: str = "55") -> set:
    d = norm_phone(val, country_code=country_code)
    if not d:
        return set()
    variants = {d}
    if country_code and d.startswith(country_code) and len(d) > len(country_code) + 6:
        local = d[len(country_code) :]
        variants.add(local)
        # Brazil mobile optional 9th digit handling
        if country_code == "55":
            if len(d) == 13 and d[4] == "9":
                no9 = d[:4] + d[5:]
                variants.add(no9)
                variants.add(no9[2:])
            elif len(d) == 12:
                with9 = d[:4] + "9" + d[4:]
                variants.add(with9)
                variants.add(with9[2:])
    return variants


def norm_name(val: str) -> str:
    if not val:
        return ""
    s = unicodedata.normalize("NFKD", str(val)).encode("ascii", "ignore").decode("ascii")
    s = s.lower()
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    tokens = [t for t in s.split() if t and t not in LEGAL_SUFFIXES]
    return " ".join(tokens)


def clean_single_line(val: str, max_len: int = None) -> str:
    if val is None:
        return ""
    s = re.sub(r"[\r\n\t]+", " ", str(val))
    s = re.sub(r"\s{2,}", " ", s).strip()
    if max_len is not None:
        s = s[:max_len]
    return s


def load_existing(csv_paths, country_code: str = "55"):
    instas = set()
    phones = set()
    names = set()

    for p in csv_paths:
        if not p or not os.path.exists(p):
            continue
        with open(p, encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                ig = norm_insta(row.get("instagram", ""))
                if ig:
                    instas.add(ig)
                for key in ("whatsapp", "whatsapp_bio", "telefone_maps", "telefone", "phone"):
                    for v in phone_variants(row.get(key, ""), country_code=country_code):
                        phones.add(v)
                nm = norm_name(row.get("empresa", "") or row.get("company", ""))
                if nm:
                    names.add(nm)
    return instas, phones, names


def cmd_check(args):
    exclude_paths = [p for p in [args.exclude, args.current] if p]
    instas, phones, names = load_existing(exclude_paths, country_code=args.country_code)

    with open(args.candidates_json, encoding="utf-8") as f:
        candidates = json.load(f)

    kept = []
    dupes = []
    seen_ig = set()
    seen_phones = set()
    seen_names = set()

    for c in candidates:
        ig = norm_insta(c.get("instagram", ""))
        pv = phone_variants(c.get("telefone_maps", ""), args.country_code) | phone_variants(
            c.get("whatsapp_bio", ""), args.country_code
        )
        nm = norm_name(c.get("empresa", ""))

        reason = None
        if ig and (ig in instas or ig in seen_ig):
            reason = f"instagram:{ig}"
        elif pv and (pv & phones or pv & seen_phones):
            reason = f"phone:{sorted(pv)[0]}"
        elif nm and (nm in names or nm in seen_names):
            reason = f"name:{nm}"

        if reason:
            dupes.append({"empresa": c.get("empresa", ""), "reason": reason})
        else:
            if ig:
                seen_ig.add(ig)
            seen_phones |= pv
            if nm:
                seen_names.add(nm)
            kept.append(c)

    print(
        json.dumps(
            {
                "total_input": len(candidates),
                "kept_count": len(kept),
                "duplicate_count": len(dupes),
                "duplicates": dupes,
                "kept": kept,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


def cmd_append(args):
    exclude_paths = [p for p in [args.exclude, args.output_csv] if p]
    instas, phones, names = load_existing(exclude_paths, country_code=args.country_code)

    with open(args.rows_json, encoding="utf-8") as f:
        rows = json.load(f)

    file_exists = os.path.exists(args.output_csv) and os.path.getsize(args.output_csv) > 0
    added = 0
    skipped = []

    parent = os.path.dirname(os.path.abspath(args.output_csv))
    if parent:
        os.makedirs(parent, exist_ok=True)

    with open(args.output_csv, "a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        if not file_exists:
            writer.writeheader()

        for r in rows:
            ig = norm_insta(r.get("instagram", ""))
            pv = phone_variants(r.get("telefone_maps", ""), args.country_code) | phone_variants(
                r.get("whatsapp_bio", ""), args.country_code
            )
            nm = norm_name(r.get("empresa", ""))

            if (ig and ig in instas) or (pv and (pv & phones)) or (nm and nm in names):
                skipped.append(r.get("empresa", ""))
                continue

            clean_row = {}
            for col in COLUMNS:
                val = r.get(col, "")
                if val is None:
                    val = ""
                if col == "instagram":
                    val = norm_insta(val)
                elif col in ("telefone_maps", "whatsapp_bio"):
                    val = norm_phone(val, country_code=args.country_code)
                elif col in ("post1_legenda", "post2_legenda", "post3_legenda"):
                    val = clean_single_line(val, max_len=300)
                elif col in ("bio", "observacao", "nome_perfil", "empresa", "cidade"):
                    val = clean_single_line(val)
                clean_row[col] = val

            writer.writerow(clean_row)
            if ig:
                instas.add(ig)
            phones |= pv
            if nm:
                names.add(nm)
            added += 1

    with open(args.output_csv, encoding="utf-8", newline="") as f:
        all_rows = list(csv.DictReader(f))
    counts = Counter(r["triagem"] for r in all_rows)

    print(
        json.dumps(
            {
                "added": added,
                "skipped_duplicates": skipped,
                "total_in_csv": len(all_rows),
                "triagem_counts": dict(counts),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


def cmd_validate(args):
    if not os.path.exists(args.output_csv):
        print(json.dumps({"error": f"File not found: {args.output_csv}"}))
        sys.exit(1)

    instas_ex, phones_ex, names_ex = load_existing(
        [args.exclude] if args.exclude else [], country_code=args.country_code
    )

    with open(args.output_csv, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        header_ok = reader.fieldnames == COLUMNS
        rows = list(reader)

    issues = []
    overlaps = []
    seen_ig = set()

    if not header_ok:
        issues.append({"row": 1, "field": "header", "detail": f"Expected {COLUMNS}, got {reader.fieldnames}"})

    for i, r in enumerate(rows, 2):
        ig = r.get("instagram", "")
        if "@" in ig or ig != ig.lower():
            issues.append({"row": i, "field": "instagram", "detail": ig})
        if ig and ig in seen_ig:
            issues.append({"row": i, "field": "instagram", "detail": f"duplicate inside CSV: {ig}"})
        if ig:
            seen_ig.add(ig)
            if ig in instas_ex:
                overlaps.append({"row": i, "field": "instagram", "value": ig})

        nm = norm_name(r.get("empresa", ""))
        if nm and nm in names_ex:
            overlaps.append({"row": i, "field": "empresa", "value": r.get("empresa", "")})

        for col in ("telefone_maps", "whatsapp_bio"):
            val = r.get(col, "")
            if val:
                if not re.fullmatch(r"\d{8,15}", val):
                    issues.append({"row": i, "field": col, "detail": f"non-digits or bad length: {val}"})
                if phone_variants(val, args.country_code) & phones_ex:
                    overlaps.append({"row": i, "field": col, "value": val})

        for col in ("post1_data", "post2_data", "post3_data"):
            val = r.get(col, "")
            if val and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", val):
                issues.append({"row": i, "field": col, "detail": val})

        for col in ("post1_legenda", "post2_legenda", "post3_legenda"):
            val = r.get(col, "")
            if len(val) > 300 or "\n" in val or "\r" in val:
                issues.append({"row": i, "field": col, "detail": f"length={len(val)} or newline"})

        tri = r.get("triagem", "")
        if tri not in VALID_TRIAGEM:
            issues.append({"row": i, "field": "triagem", "detail": tri})

    triagem_counts = dict(Counter(r.get("triagem", "") for r in rows))
    ok_by_city = dict(Counter(r.get("cidade", "") for r in rows if r.get("triagem") == "ok"))

    result = {
        "valid": len(issues) == 0 and len(overlaps) == 0,
        "total_rows": len(rows),
        "triagem_counts": triagem_counts,
        "ok_by_city": ok_by_city,
        "issues": issues,
        "overlaps_with_exclusion": overlaps,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["valid"]:
        sys.exit(2)


def main():
    parser = argparse.ArgumentParser(description="Lead prospecting dedup, checkpoint & validation helper.")
    parser.add_argument("--country-code", default="55", help="Default country calling code (default: 55)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="Check candidate JSON list against exclusion/current CSVs")
    p_check.add_argument("candidates_json")
    p_check.add_argument("--exclude", default="", help="Path to existing prospected CSV")
    p_check.add_argument("--current", default="", help="Path to current batch CSV")
    p_check.set_defaults(func=cmd_check)

    p_append = sub.add_parser("append", help="Normalize and append mini-batch rows JSON to output CSV")
    p_append.add_argument("rows_json")
    p_append.add_argument("output_csv")
    p_append.add_argument("--exclude", default="", help="Path to existing prospected CSV")
    p_append.set_defaults(func=cmd_append)

    p_val = sub.add_parser("validate", help="Validate output CSV schema, formatting, and deduplication")
    p_val.add_argument("output_csv")
    p_val.add_argument("--exclude", default="", help="Path to existing prospected CSV")
    p_val.set_defaults(func=cmd_validate)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
