# Replication and decision protocol

1. Freeze a damage-based sample: event, footprint, affected section or eligible programme, and pre-event contracts. Do not define the sample by recipients or payouts. Retain no observed financing and no observed delivery as separate states, not zeros. Preserve the full selection log.
2. Use a typed financing chain: authorization; lender disbursement; Treasury receipt; executing-agency receipt; award and contract signature (separate); work order; certified invoice; contractor payment; restored service or household payment. Identify amount, currency, original source page, project/facility/contract ID, implementing body and funding attribution.
3. Record precision explicitly: exact, month, interval, by-date/status snapshot, or missing. Date stamped on a notice is publication, unless it states another stage explicitly. Reject a first payment inferred from a cumulative table without the prior snapshot. A zero needs a source that covers the right scope and date.
4. Join by IDs, road chainage and scope; a shared borrower, amount, road name or storm is not enough. For co-financing, code source-specific draw conditions, waivers, and assignment separately from amounts. For insurance, split member status, in-force coverage, verified trigger, announcement, actual receipt and first tagged spend.
5. Use exact dates and bounds instead of imputation. Report overlap, attrition and missingness by stage. Route-level ordering and agency-level financial ledgers are different grains. Compare like outputs within scope. Try negative controls and adjudicate contradictions without overwriting the first reading.

## First reproducible tasks

- Run `python methods/verify_handoff.py` from the ZIP root. It tests exported milestones and makes no network requests.
- In `evidence/mozambique_freddy`, run `python check.py` and `sha256sum -c SHA256SUMS`. Reproduce the verified historic allocation, receipt and three-project expense scopes, then trace the missing contractor payment dates. The later 27-contract claim is a separate public-register match; don't present it as an output of the older checker.
- Read `evidence/samoa/Samoa_Evan_financing_clock_replication_20261210.zip`. Unzip that separate replication into its own folder and follow its README.
- For the same-road test, retrieve the primary records in `milestones.csv`. Close the work-order/cash-ordering gap before claiming pre-financing. Look for an independent financing line or design-based source of variation only after seeing the coverage table.
- For the fallback banking study, request descriptions, access and anonymous cell counts before depending on microdata. No request has been sent.

The outputs in this handoff are empirical feasibility checks and descriptive comparisons. They are not causal estimates.
