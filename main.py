import sympy
sympy.init_printing()

X_SYMBOL = sympy.symbols("x")

class Term:
    """
    A mathematical term containing zero, one or more integrals
    Integral placements are denoted by placeholder symbols:
    iota_0 to iota_i
    """
    symbolic: sympy.core.Expr
    placeholder_integrals: list

    def __init__(self, symbolic, placeholder_integrals):
        self.symbolic = symbolic
        self.placeholder_integrals = placeholder_integrals

class Integral(Term):
    """
    An indefinite integral
    """
    symbolic: sympy.core.Expr
    integrand: sympy.core.Symbol
    def __init__(self, symbolic, placeholder_integrals, integrand=X_SYMBOL):
        super().__init__(symbolic, placeholder_integrals)
        self.integrand = integrand

    def simp(self):
        self.symbolic = sympy.simplify(self.symbolic)

    def search_for_trivial_solution(self):
        """
        Searches for a known solution.
        :return: The correct Term, evaluated against set limits. (None if none exist)
        """

        integrated_term = self.search_for_trivial_antiderivative()

        if integrated_term is not None:
            # integral is indefinite
            if self.limits is None:
                return Term(integrated_term, self.placeholder_integrals)

            # evaluate antiderivative against limits
            lower = integrated_term.subs(self.integrand, self.limits[0])
            higher = integrated_term.subs(self.integrand, self.limits[1])
            return Term(higher - lower, self.placeholder_integrals)
        return None

    def search_for_trivial_antiderivative(self):
        """
        Searches for a known antiderivative.
        :return: The Antiderivative as sympy Term. (None if none exist)
        """

        polynomial = self.check_for_trivial_polynomial()
        if polynomial is not None:
            return polynomial

        return None

    def check_for_trivial_polynomial(self):
        """
        Check is this integral has the form x**n
        :return: None if not applicable, else antiderivative
        """
        if not isinstance(self.symbolic, sympy.core.Pow):
            return None

        if not self.symbolic.base == self.integrand:
            return None

        if not isinstance(self.symbolic.exp, sympy.core.Integer):
            return None

        # integral of 1/x is not polynomial
        if self.symbolic.exp == -1:
            return None

        new_exp = self.symbolic.exp + 1
        return sympy.Rational(1, new_exp) * self.symbolic.base**new_exp

if __name__ == '__main__':
    test_term = X_SYMBOL**4
    integral = Integral(test_term, [], X_SYMBOL)
    sympy.pprint(integral.search_for_trivial_antiderivative())