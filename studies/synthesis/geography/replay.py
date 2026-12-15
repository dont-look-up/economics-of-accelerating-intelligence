"""Offline regeneration from study inputs and exact certificates, no solver or network."""
import argparse
import certify
import descriptive
import diagnostics
import incidence
import overlap
import pivotal
import primary
import short_proof
import slack
import small_sets
import vintage
import weights
from cohorts import Frame
from common import BASE, RESULTS, compare, require, verify


def tables(c):
    yield primary.headline(c)
    yield descriptive.tabulate(c)
    yield weights.output(c)
    yield overlap.summary(c)
    yield diagnostics.output(c)
    yield incidence.analyze(c)
    yield vintage.output(c)
    yield dict(certified=certify.all_cases(c))
    yield pivotal.computed(c)
    yield dict(small=small_sets.build(c,certify.document('small'))[1])
    yield short_proof.proofs(c)
    yield dict(slack=slack.build(c,certify.document('slack'))[1])


def regenerate(write=False):
    for token in ('PRIOR','DESIGN','CLARIFY','PRIMARY'):
        verify(token+'.sha256')
    verify('PRIMARY.lock')
    c = Frame()
    files = []
    for outputs in tables(c):
        for name, values in outputs.items():
            path = RESULTS/(name+'.csv')
            require(path not in files, 'multiple writers for '+name)
            compare(path,values,write)
            files.append(path)
    require(set(files)==set(RESULTS.glob('*.csv')), 'unreconciled result tables')
    for token in ('FIRST','EXTENSION','CANDIDATE','PIVOTS','VINTAGE','SLACK'):
        verify(token+'.sha256')
    print(len(files),'CSV results verified against inputs and certificates')
    import exhibits
    for name,data in exhibits.all_tables().items():
        compare(BASE/'tables'/(name+'.tex'),data,write)
    from reader import page
    compare(BASE/'scenarios.html',page(),write)
    print('Manuscript exhibits and scenario reader checked')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write', action='store_true')
    regenerate(p.parse_args().write)
