"""Exact minimum-cost flow and projected cap thresholds.

The target is a gross partial exposure. Unknown wrappers have no weight in it.
Provider restrictions cover only entries explicitly assigned to a provider.
"""
from __future__ import annotations

from collections import defaultdict
from itertools import combinations
from math import lcm
from common import F, require, PROVIDERS


def subsets(keys):
    for s in range(1, len(keys)+1):
        yield from combinations(keys, s)


class Network:
    """Integer capacities and costs after common-denominator scaling."""

    def __init__(self):
        self.edges = []
        self.adj = defaultdict(list)
        self.left = []

    def arc(self, u, v, amount, cost=0):
        require(isinstance(amount, int) and amount >= 0 and isinstance(cost, int),
                'Integer scaling failed')
        p = len(self.edges)
        self.adj[u].append(p)
        self.adj[v].append(p+1)
        self.edges.extend([(u, v, amount, cost), (v, u, 0, -cost)])
        self.left.extend([amount, 0])
        return p

    def paths(self, source=None):
        """Bellman–Ford. All sources test the entire residual graph."""
        d = {v: 0 for v in self.adj} if source is None else {source: 0}
        pred = {}
        for _ in self.adj:
            change = False
            for p, (u, v, _, cost) in enumerate(self.edges):
                if self.left[p] and u in d and (v not in d or d[u] + cost < d[v]):
                    d[v] = d[u] + cost
                    pred[v] = p
                    change = True
            if not change:
                return d, pred
        raise AssertionError('Negative residual cycle')

    def flow(self, p):
        return self.left[p+1]

    def solve(self, source, sink, demand):
        amount = 0
        while amount < demand:
            d, prev = self.paths(source)
            if sink not in d:
                # The reachable vertices certify the maximum feasible flow.
                cut = sum(c for u, v, c, _ in self.edges if u in d and v not in d)
                require(cut == amount < demand, 'Flow cut')
                return None
            path = []
            v = sink
            while v != source:
                p = prev[v]
                path.append(p)
                v = self.edges[p][0]
                require(len(path) < len(self.adj), 'Residual cycle')
            step = min([demand-amount] + [self.left[p] for p in path])
            require(step > 0, 'Failed to augment')
            for p in path:
                self.left[p] -= step
                self.left[p ^ 1] += step
            amount += step
        # A primal feasible flow plus feasible potentials with equal objective
        # certify optimality irrespective of how an augmenting path was chosen.
        d, _ = self.paths()
        dual = demand * (d[sink] - d[source])
        net = defaultdict(int)
        obj = 0
        for p in range(0, len(self.edges), 2):
            u, v, cap, cost = self.edges[p]
            z = self.flow(p)
            rc = cost + d[u] - d[v]
            require(0 <= z <= cap and (rc >= 0 or z == cap) and
                    (rc <= 0 or z == 0), 'Reduced-cost certificate')
            dual += min(0, rc) * cap
            obj += z * cost
            net[u] += z
            net[v] -= z
        require({v: z for v, z in net.items() if z} == {source: demand, sink: -demand},
                'Conservation')
        require(dual == obj, 'Flow duality gap')
        return obj


def providers(x, scheme):
    require(scheme in ('none', 'single', 'provider'), scheme)
    return {j: PROVIDERS[j] if scheme == 'provider' else j for j in x}


def optimize(x, a, capacities, sizes, group, sense, scheme='none', k=None, restrict=None):
    """Assign x[j] to types t. Return (weighted value, witness) or None.

    If restrict is not None, all priced positions must go within restrict.
    Zero-weight positions are free to move in either direction.
    """
    require(sense in ('min', 'max'), sense)
    require((scheme == 'none') == (k is None), 'Cap specification')
    require(set(a) <= set(x) and all(w > 0 for w in a.values()), 'Weights')
    require(all(z >= 0 for z in x.values()) and sum(x.values()) > 0, 'Amounts')
    sign = -1 if sense == 'max' else 1
    group_by = providers(x, scheme)
    total = sum(x.values())
    caps = {t: min(total, c, k*sizes[t] if k is not None else total)
            for t, c in capacities.items()}
    scale = lcm(*(z.denominator for z in [*x.values(), *capacities.values(), *caps.values()]))
    money = lcm(*(z.denominator for z in a.values()))
    net = Network()
    arcs = {}
    for t, c in capacities.items():
        net.arc(t, 'sink', int(c*scale))
        for g in sorted(set(group_by.values())):
            net.arc((g, t), t, int(caps[t]*scale))
    for j, value in x.items():
        net.arc('source', j, int(value*scale))
        for t in capacities:
            if restrict is not None and j in a and t not in restrict:
                continue
            cost = sign * int(a.get(j, 0)*money) if t in group else 0
            arcs[t, j] = net.arc(j, (group_by[j], t), int(value*scale), cost)
    optimum = net.solve('source', 'sink', int(total*scale))
    if optimum is None:
        return None
    z = {(t, j): F(net.flow(arcs[t, j]), scale) if (t, j) in arcs else F()
         for t in capacities for j in x}
    for j in x:
        require(sum(z[t, j] for t in capacities) == x[j], 'Column sum')
    for t in capacities:
        require(sum(z[t, j] for j in x) <= capacities[t], 'ETF capacity')
        for g in set(group_by.values()):
            require(sum(z[t, j] for j in x if group_by[j] == g) <= caps[t],
                    'Provider capacity')
    target = sum(a[j]*z[t, j] for j in a for t in group)
    require(target == F(sign * optimum, scale*money), 'Assignment objective')
    return target, z


def greedy(x, a, capacities, group, sense):
    """Closed form with no issuer restriction."""
    require(sum(x.values()) <= sum(capacities.values()), 'Infeasible margins')
    terms = sorted(a, key=a.get, reverse=True)
    budget = sum(c for t, c in capacities.items() if (t in group) == (sense == 'max'))
    chosen = F()
    for j in terms:
        amount = min(x[j], budget)
        chosen += a[j] * amount
        budget -= amount
    return chosen if sense == 'max' else sum(x[j]*a[j] for j in a) - chosen


def min_cap(x, a, capacities, sizes, scheme, restrict):
    """Exact first feasible cap for placing the priced columns in restrict.

    A source-side subset J of wrappers sends at most
    sum_t min(C[t], k * sizes[t] * count[t, J]) to the sink, where
    count is the number of available distinct providers in J for t.
    The max-flow/min-cut theorem makes the family of inequalities sufficient.
    """
    require(scheme != 'none', 'Use a concentration rule')
    group_by = providers(x, scheme)
    critical = F()
    binding = ()
    for subset in subsets(tuple(x)):
        need = sum(x[j] for j in subset)
        slope = {t: sizes[t]*len({group_by[j] for j in subset
                                  if j not in a or t in restrict})
                 for t in capacities}
        order = sorted([t for t in slope if slope[t]],
                       key=lambda t: F(capacities[t], slope[t]))
        room = sum(slope.values())
        for t in order:
            if need * slope[t] <= capacities[t] * room:
                candidate = F(need, room)
                if candidate > critical:
                    critical, binding = candidate, subset
                break
            need -= capacities[t]
            room -= slope[t]
        else:
            return None, subset
    return critical, binding


def self_test():
    # A reroute through a reverse arc is essential to attain the optimum.
    g = Network()
    g.arc('s', 'x', 1)
    g.arc('s', 'y', 1)
    g.arc('x', 'a', 1, -3)
    g.arc('x', 'b', 1, -2)
    g.arc('y', 'a', 1, -2)
    g.arc('a', 't', 1)
    g.arc('b', 't', 1)
    require(g.solve('s', 't', 2) == -4, 'Reverse arcs')
    x = {'VUG': 4, 'VOO': 3, 'VTV': 2}
    a = {'VUG': F(1, 5), 'VOO': F(1, 10)}
    c = {'A': 6, 'B': 4}
    s = {'A': 10, 'B': 6}
    for scheme in ('single', 'provider'):
        for target in ('A', 'B', 'AB'):
            k, _ = min_cap(x, a, c, s, scheme, target)
            if target != 'AB':
                require(k is None, 'Insufficient capacity')
                continue
            require(optimize(x, a, c, s, target, 'max', scheme, k, target), 'Threshold')
            require(optimize(x, a, c, s, target, 'max', scheme, k - F(1, 10000), target)
                    is None, 'Threshold lower side')
    require(greedy(x, a, c, 'B', 'min') == F(1, 10), 'Partial column')
