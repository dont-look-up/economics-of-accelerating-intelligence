"""Small checks deliberately outside the rows of the design."""
from algebra import R,ONE,ZERO,CHECK,H,energy,poles,products,coeff,exponential,dot,norm,add,times,diag
from direct import integrate,distance
import pulse


def tests():
    # Defective Jordan block and semigroup identities.
    a=((-ONE,ONE),(ZERO,-ONE))
    v=exponential(a)
    assert norm(add(v,times(((ONE,ONE),(ZERO,ONE)),-(-ONE).exp())))<R("1e-55")
    assert norm(add(dot(v,exponential(times(a,-ONE))),times(diag(2),-ONE)))<R("1e-55")
    assert poles(*CHECK[0])=="repeated" and poles(*CHECK[1])=="triple"
    for t in (R(2),R(7),R(22)):
        assert abs(products(ZERO,R("1.7"),t)[0]-energy(H/2,t))<R("1e-52")
        assert products(ONE,ZERO,t)[:2]==(0,0)
        g,j,h=products(R(".41"),R("2.5"),t)
        root=g/(2*h)
        assert abs(coeff(R(".41"),g,j,h,root)[0])<R("1e-55")
    for tau in (0.,1.7):
        truth=tuple(map(float,products(R(".41"),R(str(tau)),7)))
        approx,report=integrate(.41,tau,7)
        assert distance(truth,approx)<1.e-8
        alt,report=integrate(.41,tau,7,.12,.21)
        assert report["identity"]<1.e-10
    assert abs(pulse.area(.55)-pulse.run([(.55,0.)],2048))<1.e-12
    assert pulse.flow(0.)==0. and pulse.g(.5)>pulse.g(.2)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Use unoptimized Python")
    tests()
    print("Synthetic checks passed")
