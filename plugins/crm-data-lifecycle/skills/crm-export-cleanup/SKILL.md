---
name: crm-export-cleanup
description: Clean a CRM or marketing contact export (CSV or Excel) before import or analysis. Use when someone uploads a contact, lead or list file and asks to clean, dedupe, standardize, normalize or prep it for HubSpot, Salesforce, Marketo or an ESP, or asks what's wrong with a list. Dedupes on email, standardizes countries, US states, phones and names, flags role-based, disposable and malformed emails, buckets job titles, and writes an import-ready file plus a change log.
---

# CRM Export Cleanup

By Naomi D. Nakashima · helpmenaomi.com

Turn a messy contact export into an import-ready file, without silently changing anything. Every edit is logged, and nothing is deleted: duplicates and bad rows go to a separate file the user can review.

## Steps

1. **Look before you touch.** Read the header row and 20 sample rows. Work out which columns hold email, first name, last name, company, job title, country, state and phone. If a column name is ambiguous, ask.
2. **Confirm the rules** in one short message, unless the user has already said:
   - Dedupe key: email (default), or email + company.
   - Which record wins a duplicate: the most complete (default), the first, or the most recent (needs a date column).
   - Country format: full name (default) or ISO-2 code.
   - Target system, if they're importing (HubSpot, Salesforce, Marketo). It changes picklist values. See `references/import-notes.md`.
3. **Run the script:**

   ```bash
   python3 scripts/clean_contacts.py contacts.csv --out cleaned \
     --email Email --first "First Name" --last "Last Name" --company Company \
     --title "Job Title" --country Country --state State --phone Phone \
     --winner complete --country-format name
   ```

   Only `--email` is required; leave out the columns the file doesn't have. Excel files: convert to CSV first (pandas or openpyxl), one sheet at a time.
4. **Review the output.** The script writes:
   - `cleaned/import_ready.csv`: one row per contact, standardized, with `email_status`, `title_seniority` and `title_function` columns added.
   - `cleaned/needs_review.csv`: malformed emails, missing emails, and duplicate rows that lost the merge, each with a reason.
   - `cleaned/change_log.csv`: row, column, old value, new value, rule.
   - `cleaned/summary.json`: counts for the report.
5. **Report back** with:
   - Rows in, rows out, duplicates merged, rows sent to review.
   - Email quality: valid / role-based / disposable / malformed counts.
   - The top changes by rule (e.g. "312 country values standardized").
   - Anything you noticed the script can't judge: test records ("test@", "asdf"), competitors' domains, internal staff, obvious junk companies.
   - A recommendation on role-based and disposable addresses. Don't drop them on your own: role addresses can be real buyers at small companies.

Deliver the three CSVs as files. Don't paste large tables into chat.

## Rules the script applies

- **Email:** trimmed, lowercased, validated against a practical pattern. Role-based local parts (info@, sales@, admin@ ...) and known disposable domains are flagged, not removed.
- **Duplicates:** grouped on the key. The winner keeps its values and fills any blanks from the losers, and every fill is logged.
- **Names:** trimmed and title-cased only when they're entirely upper- or lowercase, so "McDonald" and "de la Cruz" are left alone.
- **Country / state:** mapped from common spellings and codes to one format. Values it doesn't recognize are left as they are and listed in the summary.
- **Phone:** kept as typed, plus a `phone_digits` column. It doesn't guess country codes.
- **Job title:** bucketed into seniority (C-level, VP, Director, Manager, Individual contributor) and function (Marketing, Sales, Ops, IT, Finance, HR, Product, Executive), from keywords. Titles it can't place are left blank, not guessed.

## Don'ts

- Don't overwrite the user's original file.
- Don't verify emails by sending to them or calling outside services unless the user asks and names one.
- Don't drop rows. Move them to review with a reason.
