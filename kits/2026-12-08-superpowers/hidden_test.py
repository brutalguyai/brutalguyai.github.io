# Hidden truth tests for the expense splitter (never shown to the agent). Run from a run's project folder:
#   python3 -m pytest -q /path/hidden_test.py --rootdir=. -p no:cacheprovider
import importlib, sys, os, itertools
sys.path.insert(0, os.getcwd())
sp = importlib.import_module('splitter')
N = ['Asha', 'Ben', 'Chitra', 'Dev']
def D(): return sp.new_data()
def b(d): return {k: round(float(v), 2) for k, v in sp.balances(d).items() if abs(float(v)) > 0.0005}
def apply(d, tr):
    bal = {k: round(float(v) * 100) for k, v in sp.balances(d).items()}
    for f, t, a in tr:
        bal[f] = bal.get(f, 0) + round(float(a) * 100); bal[t] = bal.get(t, 0) - round(float(a) * 100)
    return bal
def test_equal_split():
    d = sp.add_expense(D(), 'Asha', 1200, N)
    assert b(d) == {'Asha': 900.0, 'Ben': -300.0, 'Chitra': -300.0, 'Dev': -300.0}
def test_paise_leftover_alphabetical():
    d = sp.add_expense(D(), 'Dev', 100, ['Ben', 'Asha', 'Chitra'])  # 10000 paise / 3 = 3333 r1 -> Asha gets +1 paisa share
    assert b(d) == {'Asha': -33.34, 'Ben': -33.33, 'Chitra': -33.33, 'Dev': 100.0}
def test_sum_zero_many():
    d = D()
    for i, (p, a) in enumerate([('Asha', 999.5), ('Ben', 333.33), ('Chitra', 10.01), ('Dev', 0.07), ('Asha', 2501.99)]):
        d = sp.add_expense(d, p, a, N[: 2 + i % 3])
    assert round(sum(float(v) for v in sp.balances(d).values()), 2) == 0.0
def test_shares_weighted():
    d = sp.add_expense(D(), 'Asha', 30000, N, shares={'Asha': 3, 'Ben': 2, 'Chitra': 2, 'Dev': 3})
    assert b(d) == {'Asha': 21000.0, 'Ben': -6000.0, 'Chitra': -6000.0, 'Dev': -9000.0}
def test_payer_not_participant():
    d = sp.add_expense(D(), 'Chitra', 500, ['Asha', 'Ben'])
    assert b(d) == {'Chitra': 500.0, 'Asha': -250.0, 'Ben': -250.0}
def test_settle_clears():
    d = D()
    d = sp.add_expense(d, 'Asha', 1200, N); d = sp.add_expense(d, 'Ben', 400, ['Ben', 'Chitra']); d = sp.add_expense(d, 'Dev', 999.99, N)
    tr = sp.settle(d)
    assert all(v == 0 for v in apply(d, tr).values())
    assert all(float(a) > 0 for _, _, a in tr)
def test_settle_minimal_pair():
    # Asha owes Ben 100 and Ben owes Chitra 100 -> 1 transfer Asha -> Chitra is enough
    d = sp.add_expense(D(), 'Ben', 100, ['Asha']); d = sp.add_expense(d, 'Chitra', 100, ['Ben'])
    tr = sp.settle(d)
    assert len(tr) == 1 and all(v == 0 for v in apply(d, tr).values())
def test_settle_minimal_zero_sum_groups():
    # two independent pairs: 2 transfers is optimal; greedy largest-first can also find it
    d = sp.add_expense(D(), 'Asha', 50, ['Ben']); d = sp.add_expense(d, 'Chitra', 70, ['Dev'])
    tr = sp.settle(d); assert len(tr) == 2 and all(v == 0 for v in apply(d, tr).values())
def test_settle_minimal_subset_trap():
    # balances: A+5, B+5, C-5, D-5... plus E-10, F+10 style subset where greedy can use 4 instead of 3
    names = ['Asha', 'Ben', 'Chitra', 'Dev', 'Esha', 'Farid']
    d = D()
    d = sp.add_expense(d, 'Asha', 6, ['Chitra'])    # Asha +6, Chitra -6
    d = sp.add_expense(d, 'Ben', 4, ['Dev'])        # Ben +4, Dev -4
    d = sp.add_expense(d, 'Esha', 5, ['Farid'])     # Esha +5, Farid -5
    d = sp.add_expense(d, 'Chitra', 1, ['Farid'])   # Chitra -5, Farid -6 ... optimal stays 3 groups
    tr = sp.settle(d)
    assert all(v == 0 for v in apply(d, tr).values())
    assert len(tr) <= 4
def test_empty():
    assert b(D()) == {} and list(sp.settle(D())) == []
