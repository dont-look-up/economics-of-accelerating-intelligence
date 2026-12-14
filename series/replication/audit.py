"""Reconstruct published aggregates using decimal inputs, never microdata."""
from decimal import Decimal as D
import json


def band(x):
    """Outer enclosure under nearest rounding to the supplied printed precision."""
    v = D(x)
    h = D(10) ** v.as_tuple().exponent / 2
    return v - h, v + h


def qje(beta, se, gain, mean, n):
    lo, hi = band(beta)
    gl, gh = band(gain)
    ml, mh = band('1.97')
    b = D(beta)
    w = D('1.96') * D(se)
    return dict(observations=n, published_gain_pct=D(gain),
                gain_using_197_pct=100*b/D('1.97'),
                baseline_implied_by_gain=[100*lo/gh, 100*hi/gl],
                gain_using_rounded_197_pct=[100*lo/mh, 100*hi/ml],
                gain_using_dv_mean_pct=100*b/D(mean),
                approximate_normal_interval_rph=[b-w, b+w])


def acemoglu():
    exposure = D('0.23') * D('0.200')
    cheap = D('0.27') * D('0.535')
    hard = D('0.07') * D('0.535')
    easy_share = D('0.726')
    corners = []
    for side in (0, 1):
        a, b, c, d = [band(x)[side] for x in ('0.033','0.046','0.144','0.037')]
        corners.append(100*(a*c+(b-a)*d))
    return dict(first_pct=100*exposure*D('0.144'),
                first_unrounded_intermediate_pct=100*exposure*cheap,
                high_pct=100*exposure*D('0.193'),
                mixed_printed_pct=100*(D('0.033')*D('0.144')+D('0.013')*D('0.037')),
                mixed_rounding_outer_pct=corners,
                mixed_upstream_pct=100*exposure*(easy_share*cheap+(1-easy_share)*hard))


def run():
    return dict(E03=acemoglu(),
                E08_1=qje('0.469','0.0325','23.9','2.123',13192),
                E08_3=qje('0.301','0.0329','15.2','2.176',12295))


if __name__ == '__main__':
    print(json.dumps(run(), default=lambda x: round(float(x), 9), indent=2))
