# Nantes Métropole: EIB signature and borrower-recorded mobilisation
Created during the 5 December 2026 pilot. This is a sustainable-mobility / mitigation measurement comparator and not an adaptation outcome, cash receipt, contractor payment or causal test.

## Source locators
- EIB 20220414 signature section: https://www.eib.org/en/projects/all/20220414 (17 November 2023, €200m).
- Nantes public signing ceremony story: https://metropole.nantes.fr/actualites/l-europe-prete-200-meu-pour-les-mobilites-durables-dans-la-metropole (9 February 2024). Keep a distinct ceremonial milestone. The EIB press release is dated 12 February 2024 https://www.eib.org/fr/press/all/2024-065-la-bei-prete-200-meur-a-la-metropole-de-nantes-pour-soutenir-ses-investissements-dans-les-mobilites-durables. Neither is the account's contract date.
- 2024 executed main budget PDF p.171 (printed 169): https://medias-metropole.nantes.fr/s3fs-public/documents/2025-06/rap_CA_budget_principal_NM2024.pdf#page=171
- 2024 executed annexes PDF p.286 (printed 22): https://medias-metropole.nantes.fr/s3fs-public/documents/2025-06/rap_CA_budgets_annexes_NM2024.pdf#page=286
- 2024 financial report PDF p.9: https://medias-metropole.nantes.fr/s3fs-public/documents/2025-06/rap_rapport_financier_NM2024.pdf#page=9
- 2025 executed main budget PDF p.115 (printed 113): https://medias-metropole.nantes.fr/s3fs-public/documents/2026-06/rap_CFU_budget_principal_NM2025.pdf#page=115
- 2025 executed annexes PDF p.396 (printed 48), definition p.398: https://medias-metropole.nantes.fr/s3fs-public/documents/2026-06/rap_CFU_budgets_annexes_NM2025.pdf#page=396
- 2025 financial report PDF p.10: https://medias-metropole.nantes.fr/s3fs-public/documents/2026-06/rap_rapport_financier_NM2025.pdf#page=10
- EIB 20250014, separate €200m contract with same borrower and lender: https://www.eib.org/en/projects/all/20250014 (17 July 2026).
- 25–26 June 2026 council minutes decision 36, PDF pp.104–106 approval / future offer procedure for second contract: https://leaa-citoyens.nantesmetropole.fr/arcade/api/entities/content/ebf2c560-891d-4418-886e-713c81910907#page=104

Run `python audit_nantes.py` from this folder; uses Poppler pdftotext and standard Python, reproduces verified_mobilisation_rows.csv. PDF page numbers are 1-based. The 2024 company-wide reports reconcile only once the €20m Budget Principal row is combined with the €50m Transport annex. The 2025 €70m two draws are equal-size fixed/floating rows on one date. Five accounting lines across three dates do not necessarily imply five separate value-date payments. The borrower footnote asks for first mobilisation per line if a line funds multiple draws. Within FY2024/25 the €140m total is independently reconciled by the two annual flow reports. €60m of the commitment is not reconciled by year-end 2025, not a confirmed live undrawn balance. No separate current 2026 draw ledger was verified. The second facility must not absorb the first facility's 2024/25 rows just because headline amount, borrower, lender, and sector coincide.

For future scale tests, search executed budget scans plus accounting annexes before coding missing mobilisation. Cross-check distinct source classes for any event moving the baseline. Do not equate reported mobilisation with bank value date, construction start, or expenditure. Do not estimate identification on this purposive case sample.
