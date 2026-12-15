# WP05-I · Record definitions

[Column units and counts](schema.csv) · [Sources, rights and search record](sources.md) · [Computational supplement](methods.md). CSV files are UTF-8 with one header row, comma delimiter and period decimal mark. Empty cells remain empty rather than numeric zeros. Unless a result row specifies otherwise, a change is the after amount minus the benchmark amount of the **same scenario**. Money is current USD millions for the relevant base year. Production volumes use the amount worth USD 1 million at that year's basic prices. Person requirements use reported persons per million of gross output times production volume. Each order starts at USD 1 million. The figures do not track individuals, hours, vacancies, hires or full-time equivalents.

## Observed and derived inputs

Each folder in [data](data/) gives a separate 2019 or 2022 calibration from the 2025 editions.

|File and key|Contents and use|
|---|---|
|`accounts.csv` by node|Supply area and broad activity. Output, value added at basic prices, taxes less subsidies on intermediate purchases and six final-use totals over all destinations in USD 100. The sales gap is output less intermediate and final sales. Cost gap is output less intermediate use, VA and net product tax. Employee compensation is in USD 100,000 and employment in hundreds of persons.|
|`z_E.csv`, `z_M.csv`, `z_R.csv` by supplier|Each file has 81 supplying rows and 243 labeled using columns in USD 100. Interleave their rows by area and match using columns to node labels. Divide by output of the **using** activity.|
|`investment.csv` by supplying area|All 81 destinations' gross fixed capital formation in division 26 by origin in USD 100. Only the USA column enters the order. Its CIV origin has zero weight in both years.|
|`audit.csv` by statistic|Counts unless labeled as USD 100 amounts or the maximum intermediate share. Half-unit allowances use independent last-digit rounding on each printed term, including output. Tests flag failures without correcting the source.|
|`concordance.csv` by area and industry|ICIO VA and TiVA VALU in USD 100. Both the initial comparison and the adjustment for net product taxes are kept. The allowance for $n$ ICIO cells and one TiVA item is $(n+10)/2$ in these units before including tax, $(2n+10)/2$ afterwards. A compatibility flag is one for an absolute discrepancy within the allowance.|

In grouped files the suffixes E, M and R mean division C26, remaining ISIC manufacturing and all other activities. **A detailed industry letter has the original ISIC meaning instead.** For instance `USA_M` under [detailed](detailed/) denotes professional, scientific and technical activities. In the grouped files it denotes manufacturing other than C26. The use codes are HFCE (households), NPISH (nonprofit institutions serving households), GGFC (general government), GFCF (gross fixed capital formation), INVNT (inventory changes and valuables) and DPABR (direct purchases abroad). No occupation crosswalk or personal records enter.

The matched annual employment count is missing for AGO, ARE, BGD, BLR, BRN, CIV, CMR, COD, HKG, JOR, KHM, STP and ROW. Only ROW lacks compensation. These patterns hold in both years. No data-dependent dropping of trading partners. The grouped employment and compensation amounts use international counterpart W for C26, manufacturing less C26 and total less manufacturing. A zero printed employment or compensation is retained.

The seven files per year under [detailed](detailed/) retain the 4,050-industry exposure calculations without distributing the original matrices.

* Annual `accounts` gives detailed outputs, VA, taxes and cost gaps in USD 100. `satellite` keeps the 17 manufacturing categories from TiM, in the same labor units as the grouped records. C24 combines C24A and C24B, C30 combines C301 and C302T309. The rest are matched by code. The nonmanufacturing total is the residual in the grouped file.
* Annual `goods` and `rest` partition the rows by manufacturing versus other production. `p` is the price under the one-fifth cut and full pass-through. `x0` is initial gross production. `dx_s` is change at substitution elasticity $s$. Inactive rows carry no production. Annual `run` reports norm checks, the power meeting the contraction criterion, iteration counts, residual pass flags and composite price indices.
* Annual `bundles` reports original sales to the US electronics column in USD 100. The three following columns give gross output per extra million bought in the indicated proportions. `foreign` uses all non-US inputs, `domestic` all US inputs, and `foreign_E` only non-US C26. The corresponding `bundles_run` gives iteration and residual information. [raw_errors.csv](detailed/raw_errors.csv) stores the integer inputs to the calculation in [methods §5](methods.md), with one row by year and bundle.

## Scenario and exposure files

Common keys include year, case, metric, block and elasticity. A block of `E` is the US E producer including its intermediate activity. `suppliers` means US M and R, excluding those own E rounds. `USA` includes all three. `foreign` is their complement, optionally split by suffix. In a subtotal `covered` means 80 economies for compensation (`pay`), 68 for employment (`emp`) and all 81 for VA. `ex_MAR` drops Moroccan outcome weights. The 67-area employment subset still includes US employment. A missing coefficient contributes no term to a reported subtotal. It does not remove supplier links.

The main case uses $a=.2$, $\tau=\eta=1$ and a US E shock. The cases `a0`, `a10`, `a40` and `tau0`, `tau50` change their named parameter in percentage points of the whole unit. `eta0` and `eta2` set composite elasticity. `joint` applies the cut to all pay-observed E producers, preserving missing labor weights. `origin_XXX` selects the named producer instead. `local` fixes final purchases on the US. `merged` pools all foreign supplies before forming coefficients. `local_rounds` pays the external cost of imported intermediates and ends those rounds. `balanced` proportionally rescales intermediate columns to absorb the cost gap. All use their own benchmark. The elasticity grid is 0, 1, 2, 4, 8, 12.

The [results](results/) files have the following conventions.

|File|What one record describes|
|---|---|
|[origins](results/origins.csv)|An origin with benchmark purchases, US budget weight, coverage flags and eligibility for a separate shock. The last requires both measures and at least 1%. The US case is already the main case. Ten origins meet these conditions each year. The other origins account for 5.97% in 2022 and 5.96% in 2019.|
|[baseline](results/baseline.csv)|An initial block by case with budget share, gross quantity, observed labor, VA, tax, gap and outside cost.|
|[scenarios](results/scenarios.csv)|One equilibrium. Producer and composite prices, US E final quantity and spending share and total spending in levels. Changes in gross quantity, labor, VA, tax, cost wedge and external cost. `retained` is the new gross amount retained from unit savings. The sign flags compare US with covered at a numerical zero threshold of $10^{-12}$.|
|[nodes 2022](results/nodes_2022.csv), [nodes 2019](results/nodes_2019.csv)|Each main-case node at each grid point. `b` and `q` are initial and new final quantities. Fields ending in 0 are initial levels. Labor cells remain blank when missing.|
|[channels](results/channels.csv)|Main change split into direct intensity, scale at fixed proportions, and switching at fixed spending. The last two columns separately split the result into direct US E final deliveries and everything else. This is a second partition of the same change.|
|[checks](results/checks.csv)|Maximum column share, discrepancy rate, upper producer price, equation flag and directed-solving parameters by technology. The radius, scale and number of ticks per elasticity refer to the main sign proof only.|
|[certificate](results/certificate.csv)|One continuous comparison. The starting total and the numerator at 0 and 12 are in that measure's units. The derivative is for the numerator. Finite brackets have endpoints in integer ticks and enclosed function values. An empty bracket denotes no crossing. ROW pay digits select zero or full VA by E, M, R. Output checks use baseline dollars of production.|
|[omissions](results/omissions.csv)|For 68 and 67 reporting areas, employment, omitted production directions and cap required to reach zero. A blank tie means no adverse direction. The payroll interval adds unknown ROW pay with constant unit loadings bounded by VA.|
|[delete](results/delete.csv)|Drop a single foreign area from measured labor only. Blank if the area was already missing for that outcome.|
|[contracts](results/contracts.csv)|Fixed physical proportions versus open sourcing and a half budget in each. A blank means no strict crossing inside the contract interval.|
|[capacity](results/capacity.csv)|An order output cap, effective fraction passed through, unit and total scarcity payments, output ratio, prices and factor changes.|
|[claims](results/claims.csv)|Alternative assumptions about the mobile residual fraction and claim shares. The foreign and US envelopes reflect possible ROW pay. US low is paired with foreign high and conversely.|

## Detailed allocation and additional inputs

|File|Interpretation|
|---|---|
|[detail](results/detail.csv)|The full industry price and quantity results including the initial US E requirement, its change and the VA and tax balance.|
|[composition](results/composition.csv)|Rounding difference and proportional correction for each observed manufacturing group, in the underlying integer labor units.|
|[allocation](results/allocation.csv)|All 50 activities with broad (`pooled`) or finer manufacturing labor totals. Output and positive-VA weighting, half-to-twice bands, unconstrained allocation endpoints, and share of each proportional allocation that must be freed to erase the signed point result. If there is no opposite endpoint the latter is blank.|
|[joint](results/joint.csv)|Simultaneous unknown detail and missing labor. The adverse multiplier is persons per million or a fraction of each missing activity's VA. Test values 10,000 and 1 illustrate sensitivity. Zero needed means the initial interval already includes parity. Blank means it cannot be attained.|
|[industries](results/industries.csv)|Changes by location and activity with finer totals allocated by gross output. Mining aggregates B, transport H, power and gas D, professional activities M and IT and information J62_63. The sectoral labor splits within broad groups are assumed.|
|[nested](results/nested.csv)|Upper and import-tier elasticities, prices and domestic expenditure share, initial requirement, content per dollar by block, change and conditional parity. Imported budget reassignment reports both extremes, least share moved to reach parity, an extreme destination and half-to-twice limits. Blank if unavailable. A computed upper elasticity outside the study range is retained.|
|[inputs](results/inputs.csv)|Prices and orders agree for retention (`ret`) and using all unpassed savings on extra inputs (`inp`). Unit bill is per physical unit. Additional bill is for all post-shock US E production. Last fields sum positive and negative omitted production changes after additionally omitting Morocco.|
|[retained](results/retained.csv)|Additional bundle by model and scope. `main` uses 243 nodes. `pooled` and `fine` use 4,050. Required rate, feedback, unit saving, initial US E and annual purchases precede rates at the center and interval ends. Tie shares divide the required rate by each endpoint, so the smallest content gives the largest threshold. `retain`, `quarter` and `all` use 0, 25 and 100% of the saving. The ROW allowance is applied only to covered compensation.|
|[bill](results/bill.csv)|The ratio of new to old direct inputs for full use of the saving, the share reaching double the original level and the feasible share truncated at one. Uses printed payroll.|
|[bundle bounds](results/bundle_bounds.csv)|Detailed integer error, feedback upper bound, adverse rates for the US and wider chain and sufficient threshold rounded upwards. Direct bounds use labor per million of compensation.|
|[concentration](results/concentration.csv)|Remove one reporter's lower contribution, keeping its purchases. The minimum required retention can exceed one. Zero contribution gives no finite ratio. The guarantee is checked separately.|
|[mix](results/mix.csv)|The actual foreign share of current inputs, adverse bounds for that mix, limiting foreign share of *new* purchases, pure-foreign and optimized direct-input cap tests, cut count and one strict example. The last four columns evaluate 90% foreign, 5% US and 5% kept. Upper values round upward and example spending fractions are verified as printed.|

## Source and display records

[Source key](sources.md) identifies releases and versions. [Queries](queries.csv) give day, search text, visible count and requested output budget. [Hits](hits.csv) map rank to [screen](screen.csv) identifiers and optional URL fragments. [Discovery](discovery.csv) lists public code-repository lookups. The [separate review screen](review/screen.csv) uses its own identifiers. The study's [elasticity inputs](elasticities.csv) use all twelve AR values with an empty lower tier to signal two tests, identical elasticities and 8.8 for the lower tier. GB supplies one pair. The [claim index](claims.csv) is distinct from the financial attribution table of the same basename.

[tables](tables/) holds eight generated TeX tables, grouped-scenario percent changes for Figure 1 [switch](tables/switch.csv) and person requirements for Figure 2 [bundles](tables/bundles.csv). The second plot's coarse and detailed lines use the same definition of the direct saving. The detailed line uses adverse allocations before the raw-error and rounding allowance. Display rounding need not preserve sums exactly.
