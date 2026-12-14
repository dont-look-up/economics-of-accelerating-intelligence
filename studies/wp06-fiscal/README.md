# WP06 · Who finances the guarantee?

**An analytical stress test of tax incidence, household arrears and sovereign debt**  
Research note 0.1 · 14 December 2026 · Conditional theory and synthetic arithmetic · Internal AI draft

## Abstract

A fiscal rule raises the same gross levy for a given debt gap regardless of who pays. If debtors pay it, part can return as higher claims against a public credit guarantee. We derive two different boundaries. First, the government can lose the ability to stabilize debt *before* all eligible repayments fail. Second, the local debt slope can reach one. In our example the first boundary occurs at a much lower debtor share of the levy. The debt path remains bounded even beyond both boundaries because the guarantee covers a limited cash flow. No empirical transition probability or national policy recommendation follows from these calculations.

## 1. Question and scope

Suppose an innovation reallocates five percentage points of value added from labor to profit. Could a tax rule that stabilizes debt in the absence of household financial stress give misleading assurances in its presence? We hold the distributional shift fixed. Nothing here identifies how much AI reduces the labor share or whether it does so.

Brollo et al. (2024, [IMF staff discussion note, summary](https://doi.org/10.5089/9798400277177.006)) frame taxation and social protection as joint responses to AI. Bohn (1998, [abstract](https://doi.org/10.1162/003355398555793)) studies how the US primary balance responds to debt. We separate gross fiscal response from the net response after contingent payments. The debt arithmetic follows [Eyraud and Wu (2015), Appendix 1, A.1–A.2](https://www.imf.org/external/pubs/ft/wp/2015/wp1567.pdf#page=43) after changing the timing of the GDP denominator. [Drehmann and Juselius (2013), abstract](https://www.bis.org/publications/working-paper-421-evaluating-early-warning-indicators-banking-crises-satisfying-policy-requirements.pdf#page=3) examine debt service as a warning indicator. Their evidence does not establish our repayment rule. This targeted reading supplies no calibration or priority claim.

## 2. Accounting and time

Annual periods. All cash flows use contemporaneous GDP as the unit. Opening government debt b equals face value due at the start divided by current GDP. Next GDP grows by a fixed g. The government rolls debt at rate r. Owners hold all government bonds, own firms, and receive all net private credit payments through a costless intermediary. The interest rate and demand for government paper are imposed. The two household groups have no foreign counterpart. Gross output here means final value added normalized to one, fully consumed privately or publicly. There is no investment, price response or monetary feedback.

Workers earn labor share w, receive transfer T and pay a payroll tax at rate τ. Owners earn 1−w and pay a profit tax at rate π. A levy L = k(b−b*) applies to opening debt above target along the simulated paths. A share a falls on workers. In a lagged variant use the prior opening debt instead. Each year an indexed private income claim promises a coupon d. An exemption e protects resources from collection. A missed coupon is extinguished at year end. Future promised coupons are unchanged. This represents partial default on a flow obligation. It omits principal write-downs, claims on collateral, bank runs and endogenous loan pricing.

    y = (1−τ)w + T − aL                      worker resources
    P = min(d, max(0,y−e))                  coupon collected
    q = d−P                                 unpaid coupon
    hq                                      government payout to intermediary
    (1−h)q                                  creditor loss against promise
    S = τw + π(1−w) + L − G − T − hq       primary surplus
    N = rb − S                              net government issuance
    b' = (b+N)/(1+g)                        next opening debt ratio
    Cw = y−P                                worker consumption
    Co = (1−π)(1−w) − (1−a)L + P + hq + rb − N

Government purchases are G. Substitution gives Cw + Co + G = 1 exactly. Creditor payouts enter owner income once. The missed coupon never enters GDP. Owners must absorb N and consumption must remain nonnegative. The exemption limits collection and cannot prevent after-tax resources from falling below e. A fixed interest rate and compulsory absorption by owners prevent an inference about market access. A guarantee here compensates creditors directly and has no independent credit supply benefit.

## 3. Two boundaries and a stability result

Write x = b−b*, δ = r−g, and choose G so that the initial tax base less G equals δb*, with no initial transfer or default. Let F be lost regular revenue plus the new transfer. At unchanged debt let q₀ be the **unclipped** shortfall after the shock. Assume 0 < q₀ < d, F > 0, 0 < δ < k < 1+r and a,h in [0,1]. For nonnegative x with immediate adjustment,

    (1+g)x' = (1+r−k)x + F + h min(d, q₀ + akx).                 (1)

**Result A.** The active partial-default branch has slope m = [1+r−k(1−ha)]/(1+g). The effective marginal surplus response k(1−ha) must exceed δ for contraction. The stationary candidate on this branch is

    xᵢ = (F + hq₀) / [k(1−ha)−δ].

The candidate requires a positive denominator and akxᵢ < d−q₀. Checking only the slope misses the second condition. For positive a the candidate reaches the cap at

    a_cap = (d−q₀)(k−δ) / [k(F+hd)].

This follows by equating xᵢ with the debt gap (d−q₀)/(ak) that exhausts collectable payments. With h > 0, the interior slope reaches unity at a_unit = (k−δ)/(kh). Their ratio h(d−q₀)/(F+hd) lies strictly below one. Some boundaries can lie outside [0,1].

**Result B.** Once all promised payments are missed, the slope becomes (1+r−k)/(1+g) between zero and one. The candidate gap is x_c = (F+hd)/(k−δ), admissible if q₀ + akx_c ≥ d. For a below a_cap the interior fixed point is valid. At equality the two expressions agree. For greater a the capped fixed point applies. Starting from x=0, (1) is increasing in x and moves initially upward. Iteration is monotone and bounded above by the admissible fixed point. Continuity implies convergence. This mathematical argument is economically meaningful only while budgets remain feasible. A local slope above one in a region with positive drift does not prove a global debt explosion.

**Lag check.** Inside either linear region the one-year delay yields characteristic polynomial z² − [(1+r)/(1+g)]z + K/(1+g), with K equal to the effective response on that branch. The second-order unit-disk conditions reduce to δ < K < 1+g for the positive rates here. This local result alone cannot certify stability across branch changes. Numerical checks below include the delay.

## 4. Synthetic illustration

Set r=.07, g=.02, b*=.60, τ=.30, π=.10, k=.08, d=.11, e=.30. With w=.60 initially, G=.19, q=0 and debt remains constant relative to GDP. Permanently move w to .55 and T from zero to .015. Lost revenue is .01. Thus F=.025 and q₀=.01. All numbers are chosen to expose the regimes. These values are large for a household guarantee covering a whole economy. They have no country interpretation.

For h=.5 the boundaries are a_cap=.46875 and a_unit=.75. At a=.75 the interior drift is .03/1.02 each year even though the slope is one. At a=1 the first complete coupon default occurs in year 37. The stationary debt ratio for both shares equals .60+.08/.03, about 327% of GDP. This ratio reflects the stipulated ability to borrow at 7% regardless of debt.

|Worker share a|Guarantee h|Debt after 10 years|After 20|After 20 with delay|Year 20 unpaid coupon|
|---:|---:|---:|---:|---:|---:|
|0|.5|85.81%|104.96%|107.67%|1.00%|
|.75|.5|89.41%|118.82%|121.70%|4.35%|
|1|.5|90.74%|124.64%|127.36%|5.89%|
|1|0|81.51%|97.46%|99.73%|3.89%|
|1|1|102.96%|172.29%|172.29%|9.30%|

Debt uses next opening GDP. Unpaid coupons use current GDP and immediate levy adjustment. In the first and third rows workers consume .30 and owners .51 at year 20 despite a 19.68 percentage point difference in public debt. The protected amount and owner bond purchases cause this equivalence. After the cap, further worker levies cut worker consumption directly. The h=0 comparison removes contingent government costs by construction. Ranking guarantees by sovereign debt alone ignores creditor losses and any effect on future access to credit.

## 5. What would challenge this mechanism?

The key derivative is how much additional guaranteed loss one unit of debtor levy causes, conditional on income and debt exposure. Compare affected and exempt borrowers near a tax change using predetermined loan terms and guarantee eligibility. Track payments, recoveries, lender losses and government claims separately. Anticipatory refinancing, selection into eligibility, rate resets, lender switching and common recession shocks can invalidate this design. If eligible claims do not respond, the predicted offset disappears. A smooth distribution of exemptions will generally disperse the common cap. Require evidence on that distribution before interpreting a sharp aggregate boundary. Distinguish an accounting cap from a property of actual institutions.

Cross-country comparison requires consistent definitions of gross public debt, contingent liabilities, repayment protections and the effective tax burden. A useful adverse comparison would allow owners abroad to receive guarantees without purchasing replacement government debt. Creditor residence, currency risk and yields would then need their own closure. Until such checks are possible this note belongs to the analytical stress module.

## 6. Reproduction and limits

From this directory run the following with Python 3.14.1, no dependencies or random inputs.

~~~sh
python3 -m unittest -v
python3 fiscal.py
python3 -m unittest -v
~~~

[Code](fiscal.py) evaluates five policy pairs with each of two levy timings. [Synthetic data](synthetic.csv) report seven checkpoints per path, including long iterations for convergence diagnostics. These are iteration counts, not dated forecasts. [Seven tests](test_fiscal.py) check baseline, budget identities, local derivatives, unit slope, branch selection, failure handling and the archived table. The most serious omitted channel is a price for additional sovereign risk. The note has no external empirical validation or human peer review.

## Deutsche Zusammenfassung

Wer eine zusätzliche Abgabe bezahlt, kann den Staatshaushalt selbst bei gleicher Bruttoeinnahme verändern. Zahlen verschuldete Haushalte, können sie weniger an ihre Gläubiger überweisen. Eine staatliche Garantie gleicht einen Teil davon aus. Im Rechenbeispiel reicht die fiskalische Reaktion bereits bei einem Abgabenanteil der Haushalte von 46,875 Prozent nicht mehr aus, um die Schuldenquote innerhalb des Bereichs teilweiser Zahlung zu stabilisieren. Erst bei 75 Prozent erreicht die lokale Steigung eins. Die Garantie ist begrenzt, daher wächst die Schuldenquote auch dann nicht unbegrenzt. Beide Zahlen hängen vollständig von den gewählten Annahmen ab. Eine Übertragung auf reale Länder erfordert insbesondere Daten zur Verteilung der Kreditlasten und zur Reaktion der Finanzierungskosten.
