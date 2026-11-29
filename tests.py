from main import *

A_SYMBOL = sympy.Symbol("a")
B_SYMBOL = sympy.Symbol("b")

IOTA_0 = get_integral_placeholder_symbol(0)
IOTA_1 = get_integral_placeholder_symbol(1)
IOTA_2 = get_integral_placeholder_symbol(2)

def test_simple_polynomials():
    x_5 = Integral(X_SYMBOL**5, [], X_SYMBOL)
    assert x_5.search_for_trivial_antiderivative() == X_SYMBOL**6/6

def test_printing():
    x_5 = Term(X_SYMBOL**5, [])
    assert str(x_5).strip() == "x**5"

def test_replace_with_single_term():
    """
    Insert:
        1/3 * x**3
    into:
        a * iota_0

    Expected result:
        a * (1/3 * x**3)
    """
    inner_term = Term(sympy.Rational(1, 3) * X_SYMBOL**3)
    outer_term = Term(A_SYMBOL * get_integral_placeholder_symbol(0))
    outer_term.replace_integral_placeholder_with(0, inner_term)
    assert outer_term == Term(A_SYMBOL * inner_term.symbolic)

def test_replace_with_single_integral_term():
    """
    Test, insert
        1/3 * integral(x**3)
    into
        a * iota_0
    """
    inner_integral = Integral(X_SYMBOL**3)
    inner_term = Term(sympy.Rational(1, 3) * get_integral_placeholder_symbol(0), [inner_integral])
    outer_term = Term(A_SYMBOL * get_integral_placeholder_symbol(0), [None])
    outer_term.replace_integral_placeholder_with(0, inner_term)
    assert outer_term == Term(A_SYMBOL * inner_term.symbolic, [inner_integral])

def test_replace_with_multiple_integral_term():
    """
    Test, insert
        3 * integral(x**3) * integral(x**4)
    into
        a * iota_0 * integral(x**5)

    Expected result:
        a * 3 * integral(x**3) * integral(x**4) * integral(x**5)

        integrals in order: iota_0, iota_2, iota_1

    """

    int_x_3 = Integral(X_SYMBOL**3)
    int_x_4 = Integral(X_SYMBOL**4)
    to_insert = Term(3 * IOTA_0 * IOTA_1, [int_x_3, int_x_4])

    int_x_5 = Integral(X_SYMBOL**5)
    into_term = Term(A_SYMBOL * IOTA_0 * IOTA_1, [None, int_x_5])

    into_term.replace_integral_placeholder_with(0, to_insert)
    assert into_term == Term(A_SYMBOL * 3 * IOTA_0 * IOTA_2 * IOTA_1, [int_x_3, int_x_5, int_x_4])