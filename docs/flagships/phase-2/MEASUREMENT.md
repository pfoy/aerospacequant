# Comparison measurement contract · December 21, 2026

**Decision before instrumentation.** Keep collection off. The [privacy page](../../../src/pages/privacy.astro) describes local saves, alert preferences and calculator inputs. The site has no approved cross-visit identifier or event receiver. A local file download cannot confirm a write to the reader’s filesystem. Revisit disclosure, consent, deletion, retention, access and provider logging before considering a live implementation. The [offline experiment](../../../scripts/measurement.mjs) has no application imports, persistent storage, transport or event listener. It accepts synthetic fixtures only.

## Units

A visit begins with one document load in a visible, participating browser tab. It ends on navigation away, tab close, 30 minutes without activity or UTC midnight, whichever comes first. Back from the page cache begins a fresh visit after a page hide. A filter edit within the document, rerender or hash change stays in the visit. Exclude staff, automated checks, bots, previews and unknown eligibility upstream. A visit can contribute at most one to each count. Require a deliberate selection. A default chart, shared link landing, reset or invalid result cannot by itself qualify.

The proposed first surface is the historical fiscal pair comparison. On a selection invalidate the previous render. Only a successful render for the active selection with two valid issuer series and comparable periods enables evidence events. A missing result or invalid selection closes that eligibility until another valid render. Determine eligibility inside the page. Never forward the selection. For a future pilot keep boolean visit flags in memory, discard them at visit end and publish only aggregate counts by closed UTC day, subject to a separate privacy decision. Never emit a URL, referrer, identifier, selector, name, text, file, contents, alert, amount, company, exact time or device metadata.

|Question|Numerator once per eligible visit|Denominator|Blind spot|
|---|---|---|---|
|Did a comparison finish?|Valid render following deliberate selection|Selection starts|Abandoned tabs may never flush|
|Did a reader inspect evidence?|Evidence link activated on a valid result|Completed comparisons|Opening does not establish reading|
|Did a reader request an export?|Download activation on a valid result|Completed comparisons|File completion remains unavailable|
|Did a reader save?|New save or update verified by reading the same local write back|Completed visits with a successful storage probe|Denied, full and untested storage excluded and counted as a coverage gap|
|Did a saver return?|First-time saving browser profiles reopening a saved view on UTC day seven|Initial savers with complete observation through the end of day seven|No approved linkage or continuous coverage|

One visit can inspect and export. Never sum those rates. Record storage capability separately from save success. A successful probe followed by a failed write counts in the storage denominator only. A second save cannot restart the return clock.

## Offline return experiment

One fixture represents one simulated browser profile. First confirmed save on UTC date D starts one cohort. Only a deliberate reopen on D+7 qualifies. A page load, D+6 or D+8 does not qualify. The earliest closing cutoff is 00:00 UTC on D+8. A gap on any date D through D+7 excludes that profile from both counts. Inactivity cannot establish continuous coverage. A local counter cannot distinguish cleared storage or an absent device from a missing report. Even if returning readers sent flags, the nonreturning population would be missing. Do not extrapolate.

Run `node tests/measurement.mjs` to replay the same visits twice, test duplicate events, partial periods, failed storage, midnight boundaries and exclusions. Synthetic fixtures exercise a hypothetical fully observed cohort. They do not measure staff, readers or demand.
