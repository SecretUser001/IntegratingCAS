import sympy
sympy.init_printing()

X_SYMBOL = sympy.symbols("x")

def get_integral_placeholder_symbol(number):
    return sympy.symbols(f"iota_{number}")

class Term:
    """
    A mathematical term containing zero, one or more integrals
    Integral placements are denoted by placeholder symbols:
    iota_0 to iota_i
    """
    symbolic: sympy.core.Expr
    placeholder_integrals: list

    def __init__(self, symbolic, placeholder_integrals=None):
        self.symbolic = symbolic

        if placeholder_integrals is None:
            self.placeholder_integrals = []
        else:
            self.placeholder_integrals = placeholder_integrals

    def __eq__(self, other):
        if not isinstance(other, Term):
            return False

        symbolic_equal = self.symbolic == other.symbolic
        assert self.placeholder_count() == other.placeholder_count(), "Placeholder count is different for same symbolics."
        all_placeholders_equal = all(self.get_placeholder(i) == other.get_placeholder(i) for i in range(self.placeholder_count()))

        return symbolic_equal and all_placeholders_equal

    def __repr__(self):
        return (f"{str(self.symbolic)}\n" +
                "\n".join([f"# iota_{i} = {str(self.get_placeholder(i))}" for i in range(self.placeholder_count())]))

    def substitute(self, a, b):
        self.symbolic = self.symbolic.subs(a, b)

    def rename_integral_placeholder(self, previous, new):
        self.substitute(get_integral_placeholder_symbol(previous), get_integral_placeholder_symbol(new))

    def placeholder_count(self):
        return len(self.placeholder_integrals)

    def has_no_placeholders(self):
        return len(self.placeholder_integrals) == 0

    def get_last_placeholder(self):
        return len(self.placeholder_integrals) - 1

    def get_placeholder(self, index):
        return self.placeholder_integrals[index]

    def move_last_placeholder(self, new):
        last_placeholder = self.get_last_placeholder()
        self.rename_integral_placeholder(last_placeholder, new)
        self.placeholder_integrals[new] = self.placeholder_integrals[last_placeholder]
        del self.placeholder_integrals[last_placeholder]

    def replace_integral_placeholder_with(self, number, term):
        if isinstance(term, Integral):
            self.placeholder_integrals[number] = term
            return

        if term.has_no_placeholders():
            self.substitute(get_integral_placeholder_symbol(number), term.symbolic)

            # last placeholder symbol, nothing to do
            if self.has_no_placeholders():
                return

            # plug the gap
            self.move_last_placeholder(number)
            return

        # create space for new sub-integrals
        current_placeholder_count = self.placeholder_count()
        self.placeholder_integrals += [None] * (term.placeholder_count() - 1)

        # rename placeholders of term,
        # start with the largest to avoid conflicts
        for i in range(term.placeholder_count() - 1, 0, -1):
            # count-1, since we will replace one of the placeholders
            new_index = i + current_placeholder_count - 1
            term.rename_integral_placeholder(i, new_index)
            self.placeholder_integrals[new_index] = term.get_placeholder(i)

        # plug the gap
        term.rename_integral_placeholder(0, number)
        self.placeholder_integrals[number] = term.get_placeholder(0)
        self.substitute(get_integral_placeholder_symbol(number), term.symbolic)


class Integral(Term):
    """
    A 1-dimensional integral.
    """

    symbolic: sympy.core.Expr
    integrand: sympy.core.Symbol
    def __init__(self, symbolic, placeholder_integrals=None, integrand=X_SYMBOL, limits=None):
        super().__init__(symbolic, placeholder_integrals)
        self.integrand = integrand
        self.limits = limits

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