# RD-01 · Can an Indian software export be assigned to US remote delivery?

**Finding.** Indian software services exports to the US rose by USD 18.3 billion between FY 2022–23 and FY 2025–26 at the reported nominal values. The observed margins alone do not even sign the change in the US-bound component delivered as cross-border supply (Mode 1). A study attributing remote jobs to destination markets needs more evidence.

## What the sources measure

The Reserve Bank of India (RBI) publishes software and IT-enabled service exports separately by destination (Table 5) and delivery mode (Table 8). See the [2023–24 survey](https://rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=58937) and [2025–26 survey](https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=63625). Table 5 includes Modes 1, 2 and 4. Table 8 adds commercial presence abroad (Mode 3). Their denominators differ. The US is a destination, not an invoicing currency. Europe includes the UK. Off-site delivery and Mode 1 have distinct definitions.

In FY 2025–26, 2,363 of 7,569 contacted firms responded, covering approximately 89% of estimated export value according to the RBI. Value coverage cannot establish representativeness for small employers. These are survey estimates, not a census of workers or tasks. The releases use annual average exchange rates. No deflation, PPP adjustment, seasonal adjustment or interpolation has been performed.

## Partial identification from two margins

Let T be Table 5 total, D the US destination amount and M the Mode 1 total. In a two-by-two table of US versus other destinations and Mode 1 versus remaining eligible modes, the cells are x, D−x, M−x and T−D−M+x. Their nonnegativity is both necessary and sufficient. Conditional on the three displayed margins treated as exact, the sharp bounds are

    max(0, D + M − T) ≤ x ≤ min(D, M).

|Indian fiscal year|T|D|M|US Mode 1 feasible interval, USD bn|
|---|---:|---:|---:|---:|
|2022–23|185.5|101.4|167.0|82.9 to 101.4|
|2023–24|190.7|103.2|171.3|83.8 to 103.2|
|2024–25|204.7|108.3|185.4|89.0 to 108.3|
|2025–26|221.4|119.7|202.7|101.0 to 119.7|

With unrestricted year-to-year reassignment, subtract the first upper endpoint from the last lower endpoint and vice versa. This gives **−0.4 to +36.8 billion**. For example, putting all non-Mode-1 exports outside the US initially and inside the US finally attains the lower bound. Reversing the allocations attains the upper. Restricting destination mix to be identical across modes would generate one point inside these bounds by assumption. Neither the aggregate growth nor the bounds establish an AI effect.

Allowing ±0.05 billion rounding per displayed input conservatively widens the change interval to −0.6 to +37.0 billion by the triangle inequality. These are accounting bounds, not sampling confidence intervals. The lower endpoint is near zero. Revisions and survey error could matter. No probability is assigned to any allocation.

**Decision for WP05.** Retain the bilateral destination total. Obtain a joint destination-by-mode table or carry intervals through the model. Distinguish exports from domestic value added, wages, ownership and US final demand. Extend to additional exporters and reconcile mirror data before generalizing.

## Independent labor-market compatibility check

[India PLFS, July 2023–June 2024](https://mospi.gov.in/sites/default/files/press_release/Press_note_AR_PLFS_2023_24_22092024.pdf) reports a 58.2% worker-population ratio in usual status, age 15+. [US CPS, calendar 2024](https://www.bls.gov/cps/data/aa2024/cpsaat03.htm) reports a 60.1% employment-population ratio for the civilian noninstitutional population, age 16+. Verify each independently via participation × (1 − unemployment fraction). Using rounded rates gives 58.1768% and 60.096% respectively. Both pass the rounding check. Do not rank the populations, pool the observations or attach either figure to software workers. Age, survey reference, universe and calendar differ. A common age restriction, labor definition and observation window plus sector-specific employment are prerequisites. Two countries do not represent the world.

## Reproduction and data dictionary

Run `python3 series/data/check.py` from the repository root. Standard library only, tested on Python 3.14.1. The script verifies hashes, rebuilds the table in memory, checks source links by ID, reconciles denominators, enumerates small integer tables and checks the labor accounting identity. Use `--write` only when intentionally regenerating the output and checksum file after reviewing changed inputs. No stochastic draws.

- [Source log](sources.csv) gives release keys, dates or vintage, access date, original URLs and locators. Inputs are hand-transcribed published aggregate facts from primary releases. To refresh, compare both years of each RBI release in the USD billion columns of Tables 5 and 8, then transcribe the specified PLFS and CPS totals. Preserve old vintages separately. There is no live retrieval or raw-document checksum here. Hashes cover the local extracts and computation only. Automated acquisition and independent double entry remain open.
- [Trade inputs](margins.csv) use Indian fiscal year ending March of fy_end. Annual current USD billions. Destination amounts and total exclude foreign commercial presence. The next four numeric fields are Modes 1–4 in order. Inclusive covers all four. Earlier-year columns use the following survey's displayed vintage. Changes across releases may include revisions.
- [Labor inputs](labour.csv) are percentages. Participation and employment ratios use the named population. Unemployment uses the labor force. Start and end are inclusive. No missing observations in selected fields.
- [Derived table](bounds.csv) reports D/T and M/T as percentages and bounds in current USD billions. Extra decimals support arithmetic checks only.
- Rights remain with the originating publishers where applicable. Only selected numerical observations and original analysis are included. No raw-document redistribution or blanket source license is asserted. Confirm reuse terms before bulk acquisition or distribution.
