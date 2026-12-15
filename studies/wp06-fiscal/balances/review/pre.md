# Prior derivation · WP06 F2 second reviewer

Read design.md and evidence.csv only. Not yet inspected implementation, paper or test suite. No independent authorship claim, this is a separate internal AI exercise. Let b_t be excess debt before the current fiscal flow, b_{-1}=b_0=0, U_t nonemployment in the current quarter, H_t the transfer, G_t the public creditor payment and d in {0,1} the levy lag. A full contemporaneous repricing rule r+λb_t on short debt B+b_t implies

    b_{t+1}−b_t = (r+λB)b_t + λ b_t² − k b_{t−d} + .06 U_t + H_t + G_t.

Hence over 0≤t<N, exposure W_N=Σb_t solves

    (k−r−λB) W_N = .06ΣU_t + ΣH_t + ΣG_t + λΣ b_t² − b_N + d k b_{N−1}.

If repricing is marginal only this changes. On a convergent absolutely summable path the boundary vanishes. For equal total displacement and fixed geometric survival, ΣU and ΣH also cancel across schedules, including a pure shift with an accrued final payment. Thus the lifetime gap equals (ΔΣG + λΔΣ b²)/(k−r−λB). Guarantees can depend on worker levy, payment exemptions and timing. A positive denominator is necessary for finite recovery with positive forcing, not generally a global stability certificate.

Counterexample to extrapolating finite-window or peak results to lifetime: take D=.1, a 4- vs 20-quarter ramp both beginning at 0, no guarantee or premium, no replacement, immediate levy, zero worker share. The lifetime debt exposure of each is .006/(.15*.035)=8/7. In quarters 0 through 3 the opening stocks have strictly positive sum, and the fast sum must be exactly five times that under the slow ramp by linearity. Delaying replacement without a guarantee or premium must likewise have no lifetime impact even though exposure at a short horizon changes. A different counterexample to robust stability: with λ=.004, k=.04, r=.005, B=2 and immediate levy, any opening excess b>6.75 grows under zero forcing. Forcing may move an initially safe allocation into that region. This is a mathematical extension only and might be infeasible at worker or owner budgets. I will check additional nonlinear examples before inspecting F2.

Independent pre-reading nonlinear counterexample: at zero slope, immediate levy, 0 worker share and .054 claim ratio, 4-quarter D=.1: shifting replacement one period raises lifetime public creditor payments from .02830048 to .03497425; D=.3: it lowers them from .17489565 to .16098838. This reverses an unconditional sign claim. Truncation of claim at .0243 limits exposure during the initial period. At D=.3 under the slow ramp the shift again raises public payments (.15419412 to .15829146). Arithmetic via direct scalar recursion over 5000 periods in the review shell.
