---
name: maps-instagram-lead-prospector
description: >-
  Collect, verify, deduplicate, triage, and optionally generate personalized outreach
  queues for public commercial leads from Google Maps and Instagram into structured
  UTF-8 CSVs with early discard of dormant profiles, website health checks, human-like
  pacing, read-only safety rules, and zero hardcoded location, niche, or lead list.
  Use when the user asks to prospect businesses, build a lead list or outreach queue
  from Google Maps and Instagram, or audit public Instagram business profiles for any
  custom niche and region.
---

# Maps + Instagram Lead Prospector (v2.0)

Collect public commercial data of businesses — and optionally generate a ready-to-send outreach queue — for any **custom niche**, **custom region**, and **custom outreach style** defined by the user.

---

## 1. Pre-flight Personalization (Confirm Before Running)

Before starting a batch, confirm these parameters with the user (or read them from the user's briefing file based on [templates/BRIEFING-template.md](./templates/BRIEFING-template.md)):

| Parameter | Required | Default / Guidance |
|---|---|---|
| **Niche / Sub-niches** | Yes | Defined by user (e.g., B2B suppliers, clinics, real estate, solar, logistics, law/accounting) |
| **Primary Region / Cities** | Yes | Defined by user; slice into **2 to 4 hub cities per batch** (optionally set a primary-region minimum, e.g., `>= 70%`, and a fallback region only if needed) |
| **Target `ok` Leads** | No | `30` (or custom range, e.g., `30–40`) |
| **Search Terms** | No | `6 to 10` Google Maps search phrases matching the niche/sub-niches |
| **Exclusion List (optional)** | No | Path to existing CSV (e.g., `ja-prospectados.csv`) to skip already-prospected companies |
| **Secondary Instagram Account** | Yes | Dedicated secondary research account — **NEVER** the user's main business account |
| **Outreach Queue Mode (optional)** | No | Off by default (collect only). If enabled, collect: ID prefix & start number, sender intro for WhatsApp, channel rule (mobile-only vs. landline `wa.me`), approved message examples, word-count range (default `40–70`), and forbidden phrases |
| **Country Calling Code** | No | `55` (Brazil) or user's country calling code |

> **Tip (macOS):** For multi-session runs, offer to keep the computer awake with `caffeinate -dimsu` while working, and terminate it cleanly when done.

---

## 2. Mandatory Safety Rules (Non-Negotiable)

1. **Strictly read-only.** Never like, follow, comment, send DMs/WhatsApp messages, save posts, or fill out forms during collection.
2. **Secondary account only.** Always verify the logged-in Instagram handle before inspecting profiles; never operate on the user's main commercial account.
3. **Human-like pacing on Instagram:**
   - **Per-profile pause:** wait a varied **random 10 to 25 seconds** between opening each profile.
   - **Periodic idle break:** every **10 to 20 minutes** of Instagram work (random), take a **random 3 to 5 minute pause** with zero activity (simulating a phone call or short break).
   - **Session cap:** open at most **30 Instagram profiles per session**.
   - **Daily rhythm (max 4 sessions/day):**
     - **Block 1:** up to 2 sessions (max 30 profiles each), with a **random 30 to 60 minute pause** between Session 1 and Session 2.
     - **Inter-block cooldown:** **random 3 to 4 hour pause** with zero activity on the account.
     - **Block 2:** up to 2 sessions (max 30 profiles each), with a **random 30 to 60 minute pause** between Session 3 and Session 4.
   - *Warm-up note:* If the secondary account is brand new, run Block 1 only for the first few days.
4. **Immediate stop on friction:** If Instagram or Google shows an unusual activity warning, verification challenge, CAPTCHA, login wall, or rate limit — **stop immediately**, save collected data, and report to the user. Never attempt to bypass or solve CAPTCHAs.
5. **Public commercial data only:** Collect only public business contact details. Never scrape personal data of customers or commenters. Leave uncertain fields empty — never invent data.
6. **Incremental checkpoints:** Save progress to the output CSV every **5 to 6 inspected profiles** so nothing is lost if a session stops early.

---

## 3. Step-by-Step Procedure

### Step 1 — Instagram Login Verification (90s Window)
1. Open `https://www.instagram.com/` in Chrome.
2. Check login state:
   - If already logged in, confirm it is the user's **secondary research account** (not the main business account).
   - If on the login screen, do **not** click, type, or reload — wait **90 seconds** untouched so the user can sign in manually, then verify login once. If still pending, pause and ask the user to confirm.
3. Keep the Instagram tab open and **untouched** during Steps 2 and 3.

### Step 2 — Google Maps Discovery (Separate Tab)
1. Open a separate tab at `https://www.google.com/maps`.
2. Search each `<sub-niche/term> + <city>` across the user's target cities, aiming for **50 to 75 distinct local/regional candidates** (skip national chains/franchises; prioritize listings with a website or direct Instagram link).
3. Click each listing to record accurate public fields: `empresa`, `cidade` (standardized as `City - ST`), `categoria_maps`, `nota_google`, `avaliacoes_google`, `telefone_maps`, and `site`.

### Step 3 — Local Deduplication, Website Health Check & Handle Discovery (Zero Instagram Calls)
1. Save Maps candidates to JSON and deduplicate locally via [scripts/prospect_helper.py](./scripts/prospect_helper.py):
   ```bash
   python3 scripts/prospect_helper.py check candidates.json --exclude ja-prospectados.csv --current coleta-<niche>-<YYYY-MM-DD>.csv
   ```
   Comparison normalizes `instagram` (lowercase, no `@`), phones (digits only, with/without country code and 9th digit), and `empresa` (no accents, lowercase, stripping legal suffixes).
2. For non-duplicate candidates without a direct Instagram URL in Maps:
   - Visit their official website on the non-Instagram tab to grab their Instagram link **and note website health issues** (e.g., `404`, `500`, `DNS error`, `SSL error`, `blank page`, `disconnected Wix/domain`, `under construction`, `broken IG icon`) — these are high-value commercial alerts for `observacao`.
   - If the site is down or lacks an Instagram link, search `"<company name>" "<city>" instagram` on Google (outside Instagram). Accept a handle **only** if company name, city, or phone matches. Stop Google search immediately on any CAPTCHA.
   - Re-run `prospect_helper.py check` once handles are populated so zero duplicates consume Instagram session quota.

### Step 4 — Read-Only Instagram Inspection (Early Discard + Mini-Batches + Checkpoints)
1. Inspect verified handles in **mini-batches of 5 to 6 profiles** on the open Instagram tab, respecting all safety pauses (10–25s random between profiles, 3–5 min idle break every 10–20 min, max 30 profiles/session).
2. **Early Discard (`descarte cedo`) for dormant profiles:**
   - Open **only the 1st non-pinned post** first and read its `<time datetime="...">`.
   - If that 1st non-pinned post is **older than 90 days** (or 0 posts): classify as `parado`, record only what is already visible (`nome_perfil`, `bio`, `seguidores`, `posts`, `whatsapp_bio`, `post1_data`, leaving `post1_legenda`/`post2_*`/`post3_*` empty) plus a 1-line `observacao` (noting company size/known clients if large — valuable for future reactivation campaigns). **Do NOT open posts 2 or 3.**
   - If active (`<= 90 days`, or `<= 60 days` if user prefers strict recency), inspect the **3 most recent non-pinned posts** (skipping obvious reposts/collabs from unrelated accounts) and collect `YYYY-MM-DD` dates + single-line captions (max 300 chars).
3. Also record `whatsapp_bio` (digits only if visible in bio or direct `wa.me/<digits>` link; if only a shortlink/Linktree/opaque `wa.me/message/...`, leave empty and record the link in `observacao`).
4. Save a checkpoint after every mini-batch:
   ```bash
   python3 scripts/prospect_helper.py append minibatch.json coleta-<niche>-<YYYY-MM-DD>.csv --exclude ja-prospectados.csv
   ```
5. Stop once the target `ok` count is reached. If another session is needed beyond 30 profiles, wait the mandatory inter-session (30–60 min) or inter-block (3–4 h) cooldown with zero Instagram activity.

### Step 5 — Triage Classification
Assign one exact `triagem` value to every inspected profile:
- `ok`: active local/regional business in the target region (default: post within the last 60–90 days per user's briefing).
- `pouco_ativo`: optional intermediate tier (61–90 days) if requested in the user's briefing.
- `parado`: most recent non-pinned post older than 90 days (or 0 posts) — handled via early discard.
- `privado`, `nao_existe`, `fora_da_regiao`, `pessoal`, or `grande` (national chain, franchise, major dealership, or large group with in-house marketing).
- *Sister-company check:* If a company shares an address/phone with an already-prospected brand under a different name/handle, flag it clearly in `observacao` so the user decides before outreach.

---

## 4. Output Files & Optional Outreach Queue Generation

### File A (Always Generated): Complete Collection CSV (`coleta-<niche>-<YYYY-MM-DD>.csv`)
UTF-8, comma-separated, exact 22 columns (includes all inspected rows, including discards, so dormant/invalid profiles are never re-researched):

```text
empresa,nicho,cidade,categoria_maps,nota_google,avaliacoes_google,telefone_maps,site,instagram,nome_perfil,bio,seguidores,posts,whatsapp_bio,post1_data,post1_legenda,post2_data,post2_legenda,post3_data,post3_legenda,triagem,observacao
```

Validate File A:
```bash
python3 scripts/prospect_helper.py validate coleta-<niche>-<YYYY-MM-DD>.csv --exclude ja-prospectados.csv
```

### File B (Optional — When Outreach Mode Is Enabled): Outreach Queue CSV (`fila-envio-<niche>-<YYYY-MM-DD>.csv`)
Only `ok` leads, exact 10 columns:

```text
id,empresa,nicho,canal,contato,cidade,mensagem,status,enviado_em,observacao
```

1. Write personalized messages for every `ok` lead into a JSON map matching [templates/messages.example.json](./templates/messages.example.json), following the user's briefing rules (default best practices):
   - Natural greeting + sender intro on `whatsapp` only (omitted on `direct`);
   - Real hook from a specific post (never say "in your latest post" since they may post before send) or from the profile/bio when posts lack captions;
   - One short, genuine comment on why that topic matters to their customer (no flattery);
   - One consultative closing question about digital lead handling;
   - Strict word-count range (default `40–70` words), zero emojis, zero links, zero prices/offers/meeting pitches, zero profile criticism in the message (all technical alerts go into `observacao`), zero invented facts, zero competitor mentions.
2. Build and automatically audit File B via `prospect_helper.py`:
   ```bash
   python3 scripts/prospect_helper.py build-queue \
     coleta-<niche>-<YYYY-MM-DD>.csv \
     messages.json \
     fila-envio-<niche>-<YYYY-MM-DD>.csv \
     --id-prefix LD --start-id 1 --status pendente \
     --min-words 40 --max-words 70 \
     --whatsapp-intro "Aqui é [Nome], da [Sua Empresa]."
   ```
   Channel routing defaults to mobile-only (`whatsapp` if a mobile phone exists in `whatsapp_bio` or `telefone_maps`; otherwise `direct` with `@` stripped). Pass `--allow-landline-wa` if the user wants explicit landline `wa.me/` links routed to `whatsapp` too.
3. Validate File B independently:
   ```bash
   python3 scripts/prospect_helper.py validate-queue fila-envio-<niche>-<YYYY-MM-DD>.csv \
     --min-words 40 --max-words 70 \
     --whatsapp-intro "Aqui é [Nome], da [Sua Empresa]."
   ```

---

## 5. Final Delivery Summary
Report concisely to the user:
1. Total companies found on Maps, duplicates skipped, and profiles inspected on Instagram;
2. Breakdown of inspected and `ok` leads by **sub-niche** and **city** (plus breakdown of discards);
3. If File B was generated: count of `whatsapp` vs. `direct` leads and validation status;
4. Actionable learnings/recommendations to improve the next batch's briefing (e.g., highest-yield sub-niches, dead websites spotted, regional saturation).
