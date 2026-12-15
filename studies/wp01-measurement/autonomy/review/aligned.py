"""Apply a documented post-disclosure correction to the second computation."""
import blind

before = blind.linked


def align(tab):
    records = before(tab)
    for item in records:
        reference, = {o['reference'] for o in item['obs'].values()}
        assert all(o['lang_id']==item['lang'] for o in item['obs'].values())
        item['strings']['ref'] = reference
        item['years']['ref'] = blind.years(reference)
    return records


if __name__=='__main__':
    blind.linked=align
    blind.main()
