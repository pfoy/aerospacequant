# Initial comparison baseline · December 21, 2026

**Data gap.** The seven complete UTC days from December 14 through December 20 have **0 of 7 days** of approved reader-event coverage. The eligible audience size is unknown. A zero rate would imply that an observed population did nothing, which the evidence cannot establish. No conversion or retention target is set.

## What was observed

- The [deployed release](https://121da6e5.aerospacequant.pages.dev) contains the [fiscal pair controls and CSV link](../../../src/components/FiscalPair.astro), [local save controls](../../../src/components/Follow.astro) and [saved review](../../../src/components/WatchReview.astro). Checkpoint E introduced grouped watchlists on December 21, after the window.
- Inspection of the [layout](../../../src/layouts/BaseLayout.astro), product modules and [privacy page](../../../src/pages/privacy.astro) identified no approved comparison event source. A December 21 read of the public saved page found no external script URL or common analytics beacon marker. That check cannot rule out infrastructure request logs. Requests cannot establish a valid result, confirmed save or completed download.
- No reader storage was read. Synthetic runs, staff checks, refresh cycles, article counts and pages built contribute no audience evidence.

|Metric|Numerator|Eligible denominator|Result|
|---|---|---|---|
|Rendered comparison|Unknown completions|Unknown deliberate starts|Unavailable|
|Evidence inspection|Unknown activations|Unknown completions|Unavailable|
|Export intent|Unknown download actions|Unknown completions|Unavailable|
|Export completion|No observable file confirmation|Unknown completions|Unavailable|
|Storage coverage|Unknown successful probes|Unknown completions|Unavailable|
|Confirmed save|Unknown verified writes|Unknown storage-capable completions|Unavailable|
|Return on UTC day seven|Unknown reopens|Unknown fully observed initial savers|Unavailable|

At the exclusive December 21 midnight cutoff the latest possible mature saver date is December 13. December 14 savers still need all of December 21. There are no attributable cohort records with continuous observation for either group. A missing return signal cannot be treated as churn.

Run `node tests/measurement.mjs dist` against the built site to check the workflow and [machine-readable coverage statement](../../../scripts/measurement_baseline.mjs). The dates and lack of coverage are declared historical inputs. The test verifies representation and cutoff arithmetic. It does not infer a baseline from page markup. Reopen measurement only after approval and a documented coverage check under the [measurement contract](MEASUREMENT.md).
