# WP05 / T1 · Who receives the income from an AI-assisted service export?

**Analytical research note · 14 December 2026 · synthetic examples · pending human review**

A country can export more services, retain more domestic value added, and still receive less income from the same supply chain. To see which quantities are missing from a trade table, this note constructs two economies with identical prices, employment, trade and production but opposite income changes. An ownership interval gives a test for when the sign survives missing data. No country parameters have been estimated.

## 1. Two production locations and one final customer market

Region E supplies a standardized service to foreign customers. A supplier abroad sells an intermediate AI service to E. All prices are measured in a common numeraire. The initial wage, unit labor requirement and export quantity equal one. Unit production cost falls from one to $c=l+z$ when the exporter uses $l>0$ domestic hours and pays $z$ abroad per unit. A procurement rule selects the cheaper technology, retaining manual production at parity. There are no adoption costs. This is a reduced-form cost rule. In particular a regulated cost-plus contractor may lack an incentive to adopt a cheaper process absent such a rule.

A fixed cost markup $m$ gives prices $1+m$ and $(1+m)c$. Quantity becomes $q=k c^{-e}$ with elasticity $e$ and independent demand multiplier $k$. The baseline has $k=1$. The markup is contractual, so it need not satisfy the monopoly pricing condition for $e$. A lower $k$ can stand for buyers bringing routine work in-house. When $k$ changes, the comparison includes both shocks. To isolate adoption at the new demand level compare to manual production at the same $k$.

Assume flexible quantities at fixed wages, foreign supply at a fixed fee, no taxes, depreciation, cross-border wages, or third inputs. The foreign supplier pays foreign factors $(1-s)z$ per unit and earns margin $s$. All profits are distributed. A fraction $b$ of E's downstream profits accrues abroad, while E's residents own fraction $f$ of the supplier. Shares are pre-existing, constant within each comparison. Other lines of business are held fixed. This is a partial-equilibrium income account, with no external balance requirement, feedback from income to demand or consumer surplus.

## 2. Accounting before inference

|Flow per period|Initial|After adoption|
|---|---:|---:|
|Gross exports|$1+m$|$(1+m)cq$|
|Imported intermediates|0|$zq$|
|Domestic value added|$1+m$|$(l+mc)q$|
|Wage income|1|$lq$|
|Net primary income from abroad|$-bm$|$(fsz-bmc)q$|
|Resident income attributable to this chain|$1+(1-b)m$|$[l+(1-b)mc+fsz]q$|

Subtract the entire fee once as an intermediate import. Add back only the resident claim on upstream profit. The remaining foreign factor and profit income is $[z-fsz+bmc]q$. The two resident accounts sum to gross exports. This check also exposes double counting if the supplier's entire profit is deducted a second time. These are current-value sector contributions, not country GDP growth rates or utility.

## 3. Sign conditions and identification

Write $B=1+(1-b)m$ and $H=l+(1-b)mc+fsz$. Then $\Delta Y=qH-B$. For $0<c<1$, the change is positive exactly when

$$e>\frac{\log(B/(kH))}{-\log c}.$$

This follows by taking logs of $kc^{-e}H>B$. The corresponding hours threshold replaces $B$ by one and $H$ by $l$. A gain in resident income can coexist with fewer hours if $H>Bl$, equivalently $(1-b)mz+fsz>0$, provided the elasticity interval intersects the feasible domain. Less labor per unit alone cannot sign the employment effect.

For positive upstream rents, the resident ownership threshold is

$$f^*=\frac{B/q-l-(1-b)mc}{sz}.$$

The sign is positive for $f>f^*$. A threshold above one excludes a gain through this ownership channel. At zero rents, ownership is irrelevant. Also

$$\partial_b\Delta Y=m(1-cq),\qquad \partial_f\Delta Y=qsz.$$

Foreign downstream ownership dampens gains when downstream profits expand but shifts part of losses abroad when profits contract. For independent intervals on $b$ and $f$, the exact range of $\Delta Y$ follows by evaluating the four corners, since the expression is affine in these two shares. If one holding finances the other, these corners may be infeasible. Restrict optimization to the joint ownership set. A positive point estimate inside a range spanning zero does not establish a positive sign.

## 4. Synthetic counterexamples

Choose $l=0.55$, $z=0.25$, $m=0.4$, $e=2.25$, $s=0.8$. These values were selected to demonstrate a reversal. Each row uses its own initial resident-income baseline. Results are differences in numeraire units per period except for the hours column.

|Demand k|Foreign downstream b|Resident upstream f|Hours after|Change in domestic VA|Change in resident income|
|---:|---:|---:|---:|---:|---:|
|1|0.8|0|0.90868|+0.03736|−0.06558|
|1|0.8|0.25|0.90868|+0.03736|+0.01702|
|1|0|0|0.90868|+0.03736|+0.03736|
|0.8|0.8|0|0.72694|−0.25011|−0.26847|

The first two economies export 1.85040 and import 0.41304 each. Their initial resident income is 1.08. The sign switches at approximately 19.85% resident ownership of the upstream supplier. At $k=0.8$ the threshold rises to 101.56%. The last row's fall relative to the original baseline includes the demand shock. Compared with a manual producer facing the same reduced demand, the resident-income difference is only $0.81153-0.864=-0.05247$.

The wage bill is particularly sensitive to the boundary of the model. Suppose released hours earn fraction $r$ of the original wage making an outside good with no displaced incumbents. Additional income is $r\max(0,1-lq)$. At $r=0.8$ the first row's loss becomes a gain of 0.00747. The outside good is excluded from chain value added. If expanding firms instead bid workers away from other activities, lost output elsewhere must also be assessed. The exercise cannot price a policy that purchases equity after rents have capitalized into asset values.

## 5. Relation to published evidence and an empirical test

- **T1-A.** The World Bank [WDI GNI metadata, definition, 2025-03-03](https://data360files.worldbank.org/data360-data/metadata/WB_WDI/WB_WDI_NY_GNP_MKTP_CD.pdf#page=3) gives the bridge from domestic product to income including net receipts from abroad. Here that bridge is applied to an isolated chain under full payout.
- **T1-B.** The WTO [World Trade Report 2025, chapter B, Figure B.7](https://www.wto.org/english/res_e/booksp_e/wtr25_ch2_e.pdf#page=16) compares simulated real GDP under four technology and policy scenarios across AI exporters and importers. The income reversal here concerns resident claims at given prices. It neither replicates nor overturns the WTO projection.
- **T1-C.** [Cerutti et al., IMF WP, April 2025, abstract](https://doi.org/10.5089/9798229008570.001) connect AI exposure, preparedness and access in a multi-sector global equilibrium model. The present fixed-price-factor exercise isolates ownership conditional on a technology. It cannot infer equilibrium inequality or explain endogenous adoption.

Targeted search on 14 December 2026 for World Bank GNI definitions, WTO AI importer GDP scenarios and IMF cross-country AI spillovers. Scope limited to these locators. No novelty or systematic-review claim.

A feasible first screen would pair sector export changes with import content from international input-output data. Then obtain resident claims on foreign suppliers, foreign claims on local exporters and actual margins from ownership and financial accounts. Broad computer-service imports overstate AI fees if unrelated software is bundled and understate them if AI is embedded elsewhere. Gross bilateral flows alone identify neither $z$ nor $f$. Treat mixed expenditure as an interval and disclose missing counterparties. Observe export quantities and quality-adjusted prices separately to distinguish demand contraction from cost savings. Check adoption against actual contracts. In a linked sample, compare net factor income predicted by the accounting model to observed income and investigate undistributed profits, taxes, royalties and transfer pricing before interpreting residuals. Identifying a causal effect also requires independent variation in adoption costs or demand. No such variation has been established here.

## 6. Reproduction

Read [protocol](protocol.md). From this directory run the following using Python 3.14 and the standard library.

    python3 -B synthetic.py
    python3 -B test_chain.py
    shasum -a 256 -c SHA256SUMS

[Full grid](synthetic.csv) contains 360 deterministic parameter combinations. Base uses the parameters above. Parity uses 0.75 hours plus 0.25 fee and keeps manual production. Blank thresholds denote absent supplier rents. Recovery affects only the final column. Values are rounded to eight decimals after tests on full-precision values. There is no random seed or country-data input. Five tests cover both accounting identities, the ownership formula, the reversal, outside work, zero rents, parity and invalid inputs. Independent numerical replication and empirical validation are pending.

## Deutsche Zusammenfassung

Ein Dienstleistungsexporteur kann nach dem Einsatz ausländischer KI mehr Wertschöpfung im Inland erzielen, während den dort ansässigen Haushalten und Unternehmen weniger Einkommen zufließt. Im konstruierten Beispiel entscheiden die Eigentumsrechte am ausländischen Anbieter über das Vorzeichen. Zwei ansonsten identische Handelsstatistiken sind mit einem Verlust und mit einem Gewinn vereinbar. Bei sinkender Auslandsnachfrage reicht selbst vollständiges Eigentum am Anbieter im gewählten Beispiel nicht für einen Ausgleich. Umgekehrt kann eine ausreichend produktive Anschlussbeschäftigung den Verlust bereits ohne Beteiligung aufheben. Die Beispielwerte sind frei gewählt. Welche Konstellation tatsächlich vorliegt, lässt sich aus Exportzahlen allein nicht erschließen.
