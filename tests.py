from main import *

def test_simple_polynomials():
    x_5 = Integral(X_SYMBOL**5, [], X_SYMBOL)
    assert x_5.search_for_trivial_antiderivative() == X_SYMBOL**6/6