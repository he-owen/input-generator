from hypothesis import given, settings
from hypothesis import strategies as st


@st.composite
def constant(draw):
    return str(draw(st.integers(min_value=0, max_value=999)))


@st.composite
def factor(draw, max_depth=3):
    if max_depth <= 0:
        return draw(constant())
    if draw(st.booleans()):
        return draw(constant())
    else:
        return "(" + draw(expression(max_depth - 1)) + ")"


@st.composite
def term(draw, max_depth=3):
    result = draw(factor(max_depth))
    extras = draw(st.lists(st.tuples(st.sampled_from(["*", "/"]), factor(max_depth)), max_size=3))
    for op, f in extras:
        result += op + f
    return result


@st.composite
def expression(draw, max_depth=3):
    result = draw(term(max_depth))
    extras = draw(st.lists(st.tuples(st.sampled_from(["+", "-"]), term(max_depth)), max_size=3))
    for op, t in extras:
        result += op + t
    return result


def expr():
    return expression()

# Unlike random testing, hypothesis starts small and grows complexity over time,
# and can shrink failing inputs down to minimal examples. Unlike boundary value
# analysis or equivalence partitioning, it doesn't target specific partitions
# but instead explores the input space broadly.
@given(expr())
@settings(max_examples=50)
def test_print(expr: str):
    print(expr)
