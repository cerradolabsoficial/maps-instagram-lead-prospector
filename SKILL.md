---
name: maps-instagram-lead-prospector
description: >-
  Collect, verify, deduplicate, and triage public commercial leads from Google Maps
  and Instagram into a structured UTF-8 CSV with human-like pacing, read-only safety
  rules, incremental checkpoints, and zero hardcoded location or niche. Use when the
  user asks to prospect businesses, build a lead list from Google Maps and Instagram,
  or audit public Instagram business profiles for a custom niche and region.
---

# Maps + Instagram Lead Prospector

Collect public commercial data of businesses for any **custom niche** and **custom location/region** defined by the user. This skill is strictly for **finding, verifying, triaging, and organizing public business leads** — do not write outreach messages or contact leads during collection.

---

## 1. Pre-flight Personalization (Ask Before Running)

Before starting a collection batch, confirm these parameters with the user (or read them from the user's custom briefing file based on [templates/BRIEFING-template.md](./templates/BRIEFING-template.md)):

| Parameter | Required | Default / Guidance |
|---|---|---|
| **Niche / Sub-niches** | Yes | Defined by user (e.g., B2B suppliers, clinics, real estate, solar, construction) |
| **Region / Target Cities** | Yes | Defined by user; slice into **2 to 4 hub cities per batch** to avoid dispersion |
| **Target `ok` Leads** | No | `30` new leads approved as `ok` |
| **Search Terms** | No | `6 to 10` Google Maps search phrases matching the niche |
| **Exclusion List (optional)** | No | Path to existing CSV (e.g., `ja-prospectados.csv`) so already-prospected companies are skipped |
| **Country Calling Code** | No | `55` (Brazil) or user's country code for phone normalization |
| **Secondary Instagram Account** | Yes | Must be a **dedicated secondary research account** — NEVER the user's main business account |

> **Tip (macOS):** For long multi-session runs, ask or offer to keep the computer awake with `caffeinate -dimsu` while running, and terminate it cleanly when finished.

---

## 2. Mandatory Safety Rules (Non-Negotiable)

1. **Strictly read-only.** Never like, follow, comment, send DMs/WhatsApp messages, save posts, or fill out any forms.
2. **Secondary account only.** Always verify the logged-in Instagram handle before inspecting profiles; never operate on the user's main commercial account.
3. **Human-like pacing on Instagram:**
   - **Per-profile pause:** wait a varied **random 10 to 25 seconds** between opening each profile.
   - **Periodic idle break:** every **10 to 20 minutes** of Instagram work (random), take a **random 3 to 5 minute pause** with zero activity (simulating a phone call or short break).
   - **Session cap:** open at most **30 Instagram profiles per session**.
   - **Daily rhythm (max 4 sessions/day):**
     - **Block 1:** up to 2 sessions (max 30 profiles each), with a **random 30 to 60 minute pause** between Session 1 and Session 2.
     - **Inter-block cooldown:** **random 3 to 4 hour pause** with zero account activity.
     - **Block 2:** up to 2 sessions (max 30 profiles each), with a **random 30 to 60 minute pause** between Session 3 and Session 4.
   - *Warm-up note:* If the secondary account is brand new, start with Block 1 only for the first few days.
4. **Immediate stop on friction:** If Instagram or Google displays an unusual activity warning, verification challenge, CAPTCHA, login wall, or rate limit — **stop immediately**, save all collected data, and report to the user. Never attempt to bypass or solve CAPTCHAs.
5. **Public commercial data only:** Only collect public business contact details. Never scrape personal data of customers or commenters. If unsure about a field, leave it empty — never invent data.
6. **Incremental checkpoints:** Save progress to the output CSV every **5 to 10 inspected profiles** so no work is lost if a session stops early.

---

## 3. Step-by-Step Procedure

### Step 1 — Instagram Login Verification (90s Window)
1. Open `https://www.instagram.com/` in Chrome.
2. Check if already logged in:
   - If already logged in, confirm the handle is the user's **secondary research account** (not their main brand account).
   - If on the login screen, do **not** click, type, or reload — wait **90 seconds** untouched so the user can sign in manually, then verify login once. If still pending, pause and ask the user to confirm.
3. Keep the Instagram tab open and **untouched** during Steps 2 and 3.

### Step 2 — Google Maps Discovery (Separate Tab)
1. Open a separate tab at `https://www.google.com/maps`.
2. Search each `<search term> + <city>` combination in the user's target region, aiming for **45 to 60 distinct local/regional candidates** (skip obvious national chains/franchises).
3. Click each listing to record accurate public fields: `empresa`, `cidade` (standardized as `City - State/Region`), `categoria_maps`, `nota_google`, `avaliacoes_google`, `telefone_maps`, and `site`.

### Step 3 — Local Deduplication & Handle Discovery (Before Touching Instagram)
1. Save raw Maps candidates to a temporary JSON file and run [scripts/prospect_helper.py](./scripts/prospect_helper.py) to deduplicate against the user's exclusion CSV (if provided) and any current batch CSV:
   ```bash
   python3 scripts/prospect_helper.py check candidates.json --exclude ja-prospectados.csv --current coleta-<niche>-<YYYY-MM-DD>.csv
   ```
   Comparison normalizes `instagram` (lowercase, no `@`), phone/WhatsApp (digits only, with/without country code and mobile 9th digit), and `empresa` (no accents, lowercase, no punctuation or legal suffixes like `ltda`/`me`/`epp`). Any match is skipped.
2. For non-duplicate candidates that do not already link to Instagram in Google Maps:
   - Check their official website for an Instagram link, or search `"<company name>" "<city>" instagram` on Google (outside Instagram).
   - Only accept a handle if **company name, city, or phone number** matches.
   - Re-run `prospect_helper.py check` once handles are populated so zero duplicates consume Instagram session quota.

### Step 4 — Read-Only Instagram Inspection (Mini-Batches + Checkpoints)
1. Inspect verified handles in **mini-batches of 5 to 6 profiles** on the open Instagram tab, respecting all safety pauses (10–25s random between profiles, 3–5 min idle break every 10–20 min, max 30 profiles per session).
2. For each profile, collect:
   - `nome_perfil` (display name) and `bio` (single line);
   - `seguidores` and `posts` counts;
   - `whatsapp_bio`: digits-only WhatsApp/phone visible in the bio or direct `wa.me` link (leave empty if only a Linktree/shortlink without digits, and note the link in `observacao`);
   - **3 most recent non-pinned posts** (skip posts with the pin icon and skip obvious reposts/collabs from other accounts):
     - `post1_data`, `post2_data`, `post3_data` in `YYYY-MM-DD` (read from `<time datetime="...">`);
     - `post1_legenda`, `post2_legenda`, `post3_legenda` (max 300 characters, single line, no newlines).
3. After each mini-batch of 5–6 profiles, append and save a checkpoint via:
   ```bash
   python3 scripts/prospect_helper.py append minibatch.json coleta-<niche>-<YYYY-MM-DD>.csv --exclude ja-prospectados.csv
   ```
4. Stop as soon as the target number of `ok` leads (default 30) is reached. Keep non-`ok` profiles in the CSV as well so they are not re-researched in future batches.
   - If more profiles are needed beyond the 30-profile session cap, wait the mandatory **30 to 60 minute** inter-session pause (or **3 to 4 hour** inter-block pause after 2 sessions) with zero Instagram activity.

### Step 5 — Triage Classification
Classify every inspected profile in `triagem` using one of these exact values (measured against today's date):

- `ok`: active profile (most recent non-pinned, non-repost post within the last **60 days**), located in the user's target region, and clearly a local/regional business matching the target niche.
- `pouco_ativo`: most recent post between **61 and 90 days** ago.
- `parado`: most recent post **more than 90 days** ago (or 0 posts).
- `privado`: private account.
- `nao_existe`: broken link / page unavailable.
- `fora_da_regiao`: outside the user's target region.
- `pessoal`: personal account rather than a business.
- `grande`: national chain, franchise, major dealership, or large group with an in-house marketing team.

---

## 4. Output Format & Final Validation

Save output as `coleta-<niche-slug>-<YYYY-MM-DD>.csv` in **UTF-8**, comma-separated, with these exact 22 columns in order:

```text
empresa,nicho,cidade,categoria_maps,nota_google,avaliacoes_google,telefone_maps,site,instagram,nome_perfil,bio,seguidores,posts,whatsapp_bio,post1_data,post1_legenda,post2_data,post2_legenda,post3_data,post3_legenda,triagem,observacao
```

Formatting rules:
- `cidade`: standardized with state/region (e.g., `City - ST`).
- `instagram`: lowercase, without `@`.
- `telefone_maps` and `whatsapp_bio`: digits only with country + area code (e.g., `5511999990000`).
- Dates: `YYYY-MM-DD`.
- Captions: max 300 characters, no line breaks.

Validate the final CSV before delivering results:
```bash
python3 scripts/prospect_helper.py validate coleta-<niche-slug>-<YYYY-MM-DD>.csv --exclude ja-prospectados.csv
```

Finally, present a concise summary to the user:
1. Total companies discovered on Google Maps;
2. How many were skipped as duplicates (already in the exclusion list);
3. Total profiles inspected on Instagram;
4. Breakdown by `triagem` (`ok`, `pouco_ativo`, `parado`, `privado`, `nao_existe`, `fora_da_regiao`, `pessoal`, `grande`) and distribution across cities.
