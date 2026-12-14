"""WP06 synthetic annual fiscal stress test. All fiscal flows use current GDP units."""
from dataclasses import dataclass
from pathlib import Path
import csv


@dataclass(frozen=True)
class Economy:
    rate: float = .07
    growth: float = .02
    target: float = .60
    initial_labor: float = .60
    payroll: float = .30
    profit: float = .10
    due: float = .11
    exemption: float = .30
    reaction: float = .08

    @property
    def purchases(self):
        return self.initial_labor*self.payroll + (1-self.initial_labor)*self.profit - (
            self.rate-self.growth)*self.target

    def step(self, debt, reference, share, cover, labor=.55, transfer=.015):
        if not all(0 <= z <= 1 for z in (share, cover, labor)):
            raise ValueError("Invalid share")
        levy = self.reaction*(reference-self.target)
        taxes = self.payroll*labor + self.profit*(1-labor) + levy
        resources = (1-self.payroll)*labor + transfer - share*levy
        paid = min(self.due, max(resources-self.exemption, 0))
        loss = self.due-paid
        guarantee = cover*loss
        primary = taxes-self.purchases-transfer-guarantee
        issuance = self.rate*debt-primary
        next_debt = (debt+issuance)/(1+self.growth)
        workers = resources-paid
        owners = ((1-labor)*(1-self.profit) - (1-share)*levy + paid
                  + guarantee + self.rate*debt - issuance)
        if min(workers, owners) < 0:
            raise ValueError("Infeasible consumption")
        if abs(workers+owners+self.purchases-1) > 1e-12:
            raise ArithmeticError("Goods clearing failed")
        return dict(opening=debt, levy=levy, loss=loss, guarantee=guarantee,
                    primary=primary, issuance=issuance, closing_ratio=next_debt,
                    worker_consumption=workers, owner_consumption=owners)


def path(share, cover, delay=0, periods=200, model=Economy(), **kw):
    if delay not in (0,1):
        raise ValueError("Delay must be zero or one")
    previous = current = model.target
    for t in range(1, periods+1):
        line = model.step(current, previous if delay else current, share, cover, **kw)
        yield dict(year=t, **line)
        previous, current = current, line['closing_ratio']


def render():
    for delay in (0,1):
        for share, cover in ((0,.5),(.75,.5),(1,.5),(1,0),(1,1)):
            for row in path(share,cover,delay):
                if row['year'] in (1,5,10,20,50,100,200):
                    yield dict(delay=delay,worker_share=share,coverage=cover,
                               **{k:round(v,10) for k,v in row.items()})


if __name__ == '__main__':
    data = list(render())
    with Path(__file__).with_name('synthetic.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=data[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)
