# WP03-L · independent dynamic reconstruction

15 December 2026 UTC. The only dynamic specification received was a message from the study lead. The reviewer previously saw public-data inputs for the static US exercise and completed an independent solution of that exercise. No other matching files, implementation, results or direction were requested or inspected. This design records the assignment before computing the dynamic paths.

## System supplied

Measure calendar time in months, with B=.06, h=.25, D=.10. Initially b=B, f=a=y=0 and V=B. For each T in 6, 12, 24, 60, 120 and 240 use A(t)=min(1,t/T), c=A′, d=Dc. With X=f+a, E=w(f+k a), S=b+E, M=2hSV/(S+V), m=M/S and R=r c y, integrate

    b′ = hB − m b
    f′ = d + R − (w m+z) f
    a′ = z f − k w m a
    y′ = m E − R
    τ V′ = B + β(S−B) + ρ X²/(B+X) + η c/h − V.

If τ=0 supply V algebraically. The two such cases have η=0. The target changes just after time zero, ordinary and exposed stocks remain continuous across the ramp end, and a step at T terminates on the old branch. A step starting at T uses c=0.

The reference has w=k=1, z=r=ρ=η=0, β=.5 and τ=3. Each line below modifies only the indicated block.

| Label | Change |
|---|---|
| base | None |
| fixed | β=0, τ=0 |
| exact | β=1, τ=0 |
| delayed | β=1, τ=6 |
| response1 | ρ=1 |
| response4 | ρ=4 |
| direct | η=.06 |
| impairment | z=.12, k=.5 |
| priority | w=1.6 |
| repeat | r=2 |
| combined | w=1.6, z=.12, k=.5, r=2, ρ=1, η=.06 |

## Measurement and tests

The primary outcome is the infinite integral of b+X−B. I will separately report ordinary deviation b−B and exposed X, using the same baseline on every path. Outcomes are in stock-months. I will evaluate the ordinary deviation, X, their sum and levels at calendar month 60 from the common start and at the ramp end. Peaks refer to the full path from month zero including the post-ramp tail. Use maxima of b+X−B, b−B and X with their earliest numerical attainment, endpoints and both sides of the vector-field change at T. An initial zero ordinary deviation is eligible. Extrema with equal values to numerical precision are dated at the earlier candidate. These are continuous-time peaks to numerical accuracy, without a proof that no exceptionally narrow stationary pair lies between mesh points.

Calculate all 15 ordered faster-minus-slower contrasts per setting, reporting 12 versus 60 separately in the discussion. Signs use a ±10⁻⁷ deadband in the primary differences. The numerical target is absolute error below 10⁻⁷ for lifetime totals. No empirical calibration, probability model or preferred sign was supplied.

## Independent calculations

Use double precision with the Python standard library only. Integrate deviations u=b−B and q=V−B directly to avoid equilibrium cancellation, while carrying y and checking X+y=D A. Split each ramp at its exact endpoint and at month 60. I plan explicit fifth-order Runge–Kutta integration and a step-halving comparison with steps no larger than 1/8 and 1/16 month. Refine if needed. Bracket derivative changes and re-integrate within a step for extrema. Integrate the paths until a provable local tail envelope is below 10⁻¹⁰ stock-months or report failure. Verify special cases independently against closed forms and a no-pressure solution.

Two identities will be used in addition to stock conservation. Write L=S−B, C=X²/(B+X), J=(S−V)²/(S+V). The aggregate balance implies

    (1+β)∫L = 2(D+∫R)/h + ∫J − ρ∫C − η/h.

The ordinary equation implies

    ∫u = (B/2)∫[(1−β)L−ρ C−η c/h]/V − ∫(b′)²/(hB m).

Both use initial and limiting baseline stocks. I will derive the stability and tail conditions separately. Timing, signed components and convergence diagnostics will be retained before comparison with any supplied code. Any later additions will be marked explicitly.
