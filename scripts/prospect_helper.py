#!/usr/bin/env python3
"""
Generic deduplication, normalization, checkpoint writer, CSV validator,
and outreach-queue builder/auditor for the maps-instagram-lead-prospector skill.

Standard library only (Python 3.8+). Zero hardcoded locations, brands, or lead lists.
"""
import argparse
import csv
import json
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict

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

QUEUE_COLUMNS = [
    "id",
    "empresa",
    "nicho",
    "canal",
    "contato",
    "cidade",
    "mensagem",
    "status",
    "enviado_em",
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
EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")
FORBIDDEN_MSG_PATTERNS = [
    (re.compile(r"https?://|www\.", re.IGNORECASE), "contains URL/link"),
    (re.compile(r"\br\$|\$\s*\d", re.IGNORECASE), "contains price"),
    (re.compile(r"última postagem|ultima postagem|last post", re.IGNORECASE), "uses forbidden 'última postagem'/'last post'"),
    (re.compile(r"agende uma reuni[aã]o|marcar uma reuni[aã]o|schedule a meeting", re.IGNORECASE), "contains forbidden meeting pitch"),
]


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


def is_mobile_phone(digits: str, country_code: str = "55") -> bool:
    if not digits:
        return False
    if country_code == "55":
        return bool(re.fullmatch(r"55\d{2}9\d{8}", digits))
    return bool(re.fullmatch(r"\d{10,15}", digits))


def is_valid_phone(digits: str) -> bool:
    return bool(re.fullmatch(r"\d{8,15}", digits or ""))


def phone_variants(val: str, country_code: str = "55") -> set:
    d = norm_phone(val, country_code=country_code)
    if not d:
        return set()
    variants = {d}
    if country_code and d.startswith(country_code) and len(d) > len(country_code) + 6:
        local = d[len(country_code) :]
        variants.add(local)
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
                for key in ("whatsapp", "whatsapp_bio", "telefone_maps", "telefone", "phone", "contato"):
                    raw = row.get(key, "")
                    if key == "contato" and not re.fullmatch(r"[\d\s()+-]+", raw or ""):
                        ig_c = norm_insta(raw)
                        if ig_c:
                            instas.add(ig_c)
                        continue
                    for v in phone_variants(raw, country_code=country_code):
                        phones.add(v)
                nm = norm_name(row.get("empresa", "") or row.get("company", ""))
                if nm:
                    names.add(nm)
    return instas, phones, names


def audit_message(
    msg: str,
    canal: str,
    min_words: int = 40,
    max_words: int = 70,
    whatsapp_intro: str = "",
    allow_emojis: bool = False,
):
    issues = []
    if not msg or not msg.strip():
        return ["empty message"]
    if "\n" in msg or "\r" in msg:
        issues.append("contains newline")
    wc = len(msg.split())
    if min_words and wc < min_words:
        issues.append(f"too short ({wc} words < {min_words})")
    if max_words and wc > max_words:
        issues.append(f"too long ({wc} words > {max_words})")
    if not allow_emojis and EMOJI_RE.search(msg):
        issues.append("contains emoji")
    for rx, label in FORBIDDEN_MSG_PATTERNS:
        if rx.search(msg):
            issues.append(label)
    if whatsapp_intro:
        if canal == "whatsapp" and whatsapp_intro not in msg:
            issues.append(f"missing required WhatsApp intro: '{whatsapp_intro}'")
        elif canal == "direct" and whatsapp_intro in msg:
            issues.append("direct message should not include WhatsApp intro")
    return issues


def resolve_channel(row: dict, country_code: str = "55", allow_landline_wa: bool = False):
    wb = norm_phone(row.get("whatsapp_bio", ""), country_code=country_code)
    tm = norm_phone(row.get("telefone_maps", ""), country_code=country_code)
    ig = norm_insta(row.get("instagram", ""))

    if is_mobile_phone(wb, country_code=country_code):
        return "whatsapp", wb
    if is_mobile_phone(tm, country_code=country_code):
        return "whatsapp", tm
    if allow_landline_wa and is_valid_phone(wb):
        return "whatsapp", wb
    return "direct", ig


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
    by_city = defaultdict(Counter)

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
                if not is_valid_phone(val):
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
        by_city[r.get("cidade", "")][tri] += 1

    triagem_counts = dict(Counter(r.get("triagem", "") for r in rows))
    ok_by_city = dict(Counter(r.get("cidade", "") for r in rows if r.get("triagem") == "ok"))

    result = {
        "valid": len(issues) == 0 and len(overlaps) == 0,
        "total_rows": len(rows),
        "triagem_counts": triagem_counts,
        "ok_by_city": ok_by_city,
        "breakdown_by_city": {k: dict(v) for k, v in by_city.items()},
        "issues": issues,
        "overlaps_with_exclusion": overlaps,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["valid"]:
        sys.exit(2)


def cmd_build_queue(args):
    if not os.path.exists(args.coleta_csv):
        print(json.dumps({"error": f"Collection CSV not found: {args.coleta_csv}"}))
        sys.exit(1)

    with open(args.messages_json, encoding="utf-8") as f:
        raw_msgs = json.load(f)

    # Support either dict keyed by instagram handle OR list of {instagram, mensagem, observacao}
    msg_map = {}
    if isinstance(raw_msgs, dict):
        for k, v in raw_msgs.items():
            key = norm_insta(k)
            if isinstance(v, dict):
                msg_map[key] = (v.get("mensagem", ""), v.get("observacao", ""))
            elif isinstance(v, list) and len(v) >= 1:
                msg_map[key] = (v[0], v[1] if len(v) > 1 else "")
            else:
                msg_map[key] = (str(v), "")
    elif isinstance(raw_msgs, list):
        for item in raw_msgs:
            key = norm_insta(item.get("instagram", ""))
            if key:
                msg_map[key] = (item.get("mensagem", ""), item.get("observacao", ""))

    with open(args.coleta_csv, encoding="utf-8", newline="") as f:
        ok_rows = [r for r in csv.DictReader(f) if r.get("triagem") == "ok"]

    out_rows = []
    issues = []

    for offset, r in enumerate(ok_rows):
        lead_num = args.start_id + offset
        pad = args.id_pad
        lead_id = f"{args.id_prefix}{lead_num:0{pad}d}" if pad > 0 else f"{args.id_prefix}{lead_num}"
        ig = norm_insta(r.get("instagram", ""))
        canal, contato = resolve_channel(
            r, country_code=args.country_code, allow_landline_wa=args.allow_landline_wa
        )

        if ig not in msg_map:
            issues.append({"id": lead_id, "instagram": ig, "issues": ["missing message in messages_json"]})
            msg, obs = "", r.get("observacao", "")
        else:
            msg, obs = msg_map[ig]
            msg = clean_single_line(msg)
            obs = clean_single_line(obs or r.get("observacao", ""))
            msg_issues = audit_message(
                msg,
                canal=canal,
                min_words=args.min_words,
                max_words=args.max_words,
                whatsapp_intro=args.whatsapp_intro,
                allow_emojis=args.allow_emojis,
            )
            if msg_issues:
                issues.append({"id": lead_id, "instagram": ig, "issues": msg_issues})

        out_rows.append(
            {
                "id": lead_id,
                "empresa": r.get("empresa", ""),
                "nicho": args.nicho or r.get("nicho", ""),
                "canal": canal,
                "contato": contato,
                "cidade": r.get("cidade", ""),
                "mensagem": msg,
                "status": args.status,
                "enviado_em": "",
                "observacao": obs,
            }
        )

    parent = os.path.dirname(os.path.abspath(args.queue_csv))
    if parent:
        os.makedirs(parent, exist_ok=True)

    with open(args.queue_csv, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=QUEUE_COLUMNS, quoting=csv.QUOTE_MINIMAL)
        writer.writeheader()
        writer.writerows(out_rows)

    result = {
        "valid": len(issues) == 0,
        "queue_rows": len(out_rows),
        "canal_counts": dict(Counter(r["canal"] for r in out_rows)),
        "city_counts": dict(Counter(r["cidade"] for r in out_rows)),
        "issues": issues,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["valid"]:
        sys.exit(2)


def cmd_validate_queue(args):
    if not os.path.exists(args.queue_csv):
        print(json.dumps({"error": f"Queue CSV not found: {args.queue_csv}"}))
        sys.exit(1)

    with open(args.queue_csv, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        header_ok = reader.fieldnames == QUEUE_COLUMNS
        rows = list(reader)

    issues = []
    seen_ids = set()
    seen_contacts = set()

    if not header_ok:
        issues.append({"row": 1, "field": "header", "detail": f"Expected {QUEUE_COLUMNS}, got {reader.fieldnames}"})

    for i, r in enumerate(rows, 2):
        rid = r.get("id", "")
        if not rid or rid in seen_ids:
            issues.append({"row": i, "field": "id", "detail": f"missing or duplicate id: {rid}"})
        seen_ids.add(rid)

        canal = r.get("canal", "")
        contato = r.get("contato", "")
        if canal not in ("whatsapp", "direct"):
            issues.append({"row": i, "field": "canal", "detail": canal})
        elif canal == "whatsapp":
            valid_wa = (
                is_valid_phone(contato)
                if args.allow_landline_wa
                else is_mobile_phone(contato, country_code=args.country_code)
            )
            if not valid_wa:
                issues.append({"row": i, "field": "contato", "detail": f"invalid whatsapp contact: {contato}"})
        elif canal == "direct":
            if not contato or "@" in contato or contato != contato.lower():
                issues.append({"row": i, "field": "contato", "detail": f"invalid direct handle: {contato}"})

        if contato and contato in seen_contacts:
            issues.append({"row": i, "field": "contato", "detail": f"duplicate contact: {contato}"})
        if contato:
            seen_contacts.add(contato)

        msg_issues = audit_message(
            r.get("mensagem", ""),
            canal=canal,
            min_words=args.min_words,
            max_words=args.max_words,
            whatsapp_intro=args.whatsapp_intro,
            allow_emojis=args.allow_emojis,
        )
        if msg_issues:
            issues.append({"row": i, "field": "mensagem", "detail": "; ".join(msg_issues)})

    result = {
        "valid": len(issues) == 0,
        "total_rows": len(rows),
        "canal_counts": dict(Counter(r.get("canal", "") for r in rows)),
        "city_counts": dict(Counter(r.get("cidade", "") for r in rows)),
        "issues": issues,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["valid"]:
        sys.exit(2)


def main():
    parser = argparse.ArgumentParser(
        description="Generic lead prospecting deduplication, checkpoint, validation & outreach-queue helper."
    )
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

    p_val = sub.add_parser("validate", help="Validate collection CSV schema, formatting, and deduplication")
    p_val.add_argument("output_csv")
    p_val.add_argument("--exclude", default="", help="Path to existing prospected CSV")
    p_val.set_defaults(func=cmd_validate)

    p_build = sub.add_parser("build-queue", help="Build and audit outreach queue CSV from ok leads + messages JSON")
    p_build.add_argument("coleta_csv")
    p_build.add_argument("messages_json")
    p_build.add_argument("queue_csv")
    p_build.add_argument("--id-prefix", default="LD", help="ID prefix (default: LD)")
    p_build.add_argument("--start-id", type=int, default=1, help="Starting numeric ID (default: 1)")
    p_build.add_argument("--id-pad", type=int, default=2, help="Zero-padding width for ID numbers (default: 2)")
    p_build.add_argument("--nicho", default="", help="Override niche label in queue CSV (optional)")
    p_build.add_argument("--status", default="pendente", help="Initial status value (default: pendente)")
    p_build.add_argument("--min-words", type=int, default=40, help="Min message word count (default: 40)")
    p_build.add_argument("--max-words", type=int, default=70, help="Max message word count (default: 70)")
    p_build.add_argument("--whatsapp-intro", default="", help="Required intro phrase on WhatsApp (forbidden on direct)")
    p_build.add_argument("--allow-landline-wa", action="store_true", help="Route landline whatsapp_bio to whatsapp")
    p_build.add_argument("--allow-emojis", action="store_true", help="Allow emojis in messages")
    p_build.set_defaults(func=cmd_build_queue)

    p_vq = sub.add_parser("validate-queue", help="Validate an existing outreach queue CSV")
    p_vq.add_argument("queue_csv")
    p_vq.add_argument("--min-words", type=int, default=40)
    p_vq.add_argument("--max-words", type=int, default=70)
    p_vq.add_argument("--whatsapp-intro", default="")
    p_vq.add_argument("--allow-landline-wa", action="store_true")
    p_vq.add_argument("--allow-emojis", action="store_true")
    p_vq.set_defaults(func=cmd_validate_queue)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
