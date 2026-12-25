"""Shared arithmetic for several December 2026 case scripts: growth along a path, the yearly
return with dividends, and the interest rate for debt that is renewed. Each company's script holds
its own inputs."""

NAMES = ("Bear", "Base", "Bull")
RENEWAL = 0.076  # Baa bonds at 6.60% on December 22 (FRED), plus a point [est]


def grow(first, rates):
    line = [first]
    for rate in rates:
        line.append(line[-1] * (1 + rate))
    return line


def outcome(cash, worth, price):
    """Yearly return and the price for 15%: the exit value plus dividends at year ends 1 to 5."""

    def value(rate):
        paid = sum(d / (1 + rate) ** t for t, d in enumerate(cash, 1))
        return paid + worth / (1 + rate) ** 5

    low, high = -0.9, 2.0
    for _ in range(100):
        middle = (low + high) / 2
        low, high = (middle, high) if value(middle) > price else (low, middle)
    return low, value(0.15)
