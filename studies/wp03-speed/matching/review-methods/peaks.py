"""A post-result independent certificate in (total excess, exposed, impaired).

No chapter code or trajectory enters this module. Interval endpoints are integers
in units 2**(-180). Products in each convolution are rounded only after summing.
"""
from fractions import Fraction as Q
from itertools import product

BITS = 180
S = 1 << BITS
SUB = 16
ORDER = 12
ZERO = (0, 0)


def fixed(n, d=1):
    return n*S//d, -((-n*S)//d)


def add(*boxes):
    return sum(x[0] for x in boxes), sum(x[1] for x in boxes)


def negate(x):
    return -x[1], -x[0]


def times(n, x):
    return (n*x[0], n*x[1]) if n >= 0 else (n*x[1], n*x[0])


def sumprod(*pairs):
    # One outward rounding after taking all corner extrema.
    lo = hi = 0
    for (a, b), (c, d) in pairs:
        corners = a*c, a*d, b*c, b*d
        lo += min(corners)
        hi += max(corners)
    return lo//S, -((-hi)//S)


def divide(x, den):
    if den[0] <= 0:
        raise ArithmeticError("Nonpositive divisor")
    products = [(a*S, b) for a, b in product(x, den)]
    return min(a//b for a,b in products), max(-((-a)//b) for a,b in products)


def field_coeff(t, start, T, n):
    """Taylor arrays C[j] for C=(U,X,a) by coefficient comparison in Z C' = Z F + 2hV G."""
    B, h, z, k, d, rT = fixed(12,100), fixed(1,8), fixed(12,100), fixed(1,2), fixed(3,100*T), fixed(2,T)
    V = add(B, fixed(48,100*T))
    hB = sumprod((h,B))
    h2V = sumprod((times(2,h),V))
    C, Z, F = [start], [], []
    for i in range(n):
        u, x, a = C[i]
        half = sumprod((k,a))
        Z.append(add(u, negate(half), add(B,V) if i == 0 else ZERO))
        exposure = sumprod((d,t)) if i == 0 else d if i == 1 else ZERO
        inflow = add(d if i == 0 else ZERO, sumprod((rT,add(exposure,negate(x)))))
        F.append((add(inflow, add(hB,negate(h2V)) if i == 0 else ZERO),
                  inflow, sumprod((z,add(x,negate(a))))))
        G = V if i == 0 else ZERO, add(half,negate(x)), negate(half)
        row = []
        for kdim in range(3):
            # Z_j F_(i-j) and -Z_j (i-j+1) C_(i-j+1), excluding the term on the left.
            parts = [(h2V,G[kdim])]
            parts.extend((Z[j], F[i-j][kdim]) for j in range(i+1))
            parts.extend((Z[j], times(j-i-1,C[i-j+1][kdim])) for j in range(1,i+1))
            row.append(divide(sumprod(*parts), times(i+1,Z[0])))
        C.append(tuple(row))
    return C


def assertions():
    # Exact corner checks for mixed signs, small divisors, non-dyadic constants.
    samples = [(-S-7,-11), (-1,0), (0,12), (-19,31), (S-12,S+3), (1,S//7)]
    for x,y in product(samples, repeat=2):
        lo,hi = sumprod((x,y),(times(-2,x),y))
        for a,b,c,d in product(x,y,x,y):
            assert lo*S <= a*b-2*c*d <= hi*S
        if y[0] > 0:
            lo,hi = divide(x,y)
            for a,b in product(x,y):
                assert lo*b <= a*S <= hi*b
    for d in range(1,99):
        lo,hi = fixed(-37,d)
        assert lo*d <= -37*S <= hi*d
    try:
        divide((1,1),(0,1))
    except ArithmeticError:
        pass
    else:
        raise AssertionError("division by interval containing zero")
    for T in (12,60):
        # Independent initial rates in ordinary, fresh and impaired coordinates.
        B = Q(12,100)
        V = B+Q(48,100*T)
        d = Q(3,100*T)
        du = d + B/8 - B*V/(4*(B+V))
        first = field_coeff(ZERO,(ZERO,)*3,T,1)[1]
        for rate, box in zip((du,d,0),first):
            assert box[0] <= S*rate <= box[1]


def certify(T):
    state = (ZERO,)*3
    dt = fixed(1,SUB)
    assert dt[0] == dt[1]
    span = 0,dt[1]
    slack = -fixed(1,1000)[1],fixed(1,1000)[1]
    small = S
    book = []
    for j in range(SUB*T):
        left = fixed(j,SUB)
        step = add(left,span)
        tube = tuple(add(x,slack) for x in state)
        for it in range(4):
            # First image must lie strictly inside the proposed no-exit tube.
            # Further images may safely reduce it by intersection.
            drift = field_coeff(step,tube,T,1)[1]
            image = tuple(add(x,sumprod((span,y))) for x,y in zip(state,drift))
            if it == 0:
                for y,w in zip(image,tube):
                    assert w[0]<y[0]<=y[1]<w[1], ("escape",T,j)
            tube = tuple((max(y[0],w[0]),min(y[1],w[1])) for y,w in zip(image,tube))
            assert all(x[0] <= x[1] for x in tube)
        # Bound the derivative from the vector field, without differentiating a polynomial.
        u_dot = field_coeff(step,tube,T,1)[1][0]
        assert u_dot[0]>0, ("velocity",T,j,u_dot)
        small = min(small,u_dot[0])
        C = field_coeff(left,state,T,ORDER)
        edge = field_coeff(step,tube,T,ORDER+1)[-1]
        for row in reversed(C):
            edge = tuple(add(x,sumprod((dt,y))) for x,y in zip(row,edge))
        state = tuple((max(y[0],w[0]),min(y[1],w[1])) for y,w in zip(edge,tube))
        assert all(x[0]<=x[1] for x in state)
        if (j+1) % SUB == 0:
            book.append((T,(j+1)//SUB,*state[0],small))
    p, x, a = state
    assert p[0]>0 and a[1]<2*p[0]
    # Sharper inward derivative bound on the active face. The worst future match rate
    # at a=2p, U<=p is h since S<=B. Also check the manuscript's weaker bound.
    z = fixed(12,100)
    h = fixed(1,8)
    B = fixed(12,100)
    mstar = divide(sumprod((times(2,h),B)),add(times(2,B),p))
    def margin(m):
        return sumprod((add(times(2,z),m),p),(negate(z),x))
    main,face = margin(mstar),margin(h)
    assert face[0] >= main[0] > 0
    return book,(T,*p,*x,*a,small,main[0],face[0])


def show(n):
    # A terminating 180-place decimal expansion, without rounding.
    return ("-" if n<0 else "") + str(abs(n)//S)+"."+str((abs(n)%S)*5**BITS).zfill(BITS)


def run():
    assertions()
    by_date, end = {}, {}
    for T in (12,60):
        book, end[T] = certify(T)
        by_date[T] = book
    gap = add(end[12][1:3],negate(end[60][1:3]))
    assert gap[1] < 0
    def strings(k,rows):
        return [tuple(r[:k])+tuple(map(show,r[k:])) for r in rows]
    return {
        "months": [("T","date","U_lo","U_hi","minimum_velocity_bound"),
                   *strings(2,by_date[12]+by_date[60])],
        "peaks": [("T","U_lo","U_hi","X_lo","X_hi","a_lo","a_hi","velocity_min","margin_lower","on_face_lower"),
                  *strings(1,end.values())],
        "contrast": [("fast_minus_slow_lo","fast_minus_slow_hi"),*strings(0,[gap])]
    }


if __name__ == "__main__":
    result = run()
    for row in result["peaks"][1:]:
        print(row[0],*[x[:28] for x in row[1:]])
    print(*[x[:30] for x in result["contrast"][-1]])
