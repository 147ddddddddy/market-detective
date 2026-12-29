"""The original selection-bias exercise, independent of SPY and the network."""

import random


def after_n_down(returns, n):
    result = []
    for i in range(len(returns) - n):
        if all(returns[i + k] < 0 for k in range(n)):
            result.append(returns[i + n])
    return result


def probability_up(returns):
    return sum(r > 0 for r in returns) / len(returns) if returns else None


def expected_return(returns):
    return sum(returns) / len(returns) if returns else None


def generate_random_market(n, rng):
    return [rng.choice([-1, 1]) for _ in range(n)]


def monte_carlo(num_markets, num_days, rng):
    probabilities = []
    for _ in range(num_markets):
        sample = after_n_down(generate_random_market(num_days, rng), 3)
        probabilities.append(probability_up(sample))
    return probabilities


def select_top_markets(probabilities, k):
    eligible = [i for i, p in enumerate(probabilities) if p is not None]
    return sorted(eligible, key=lambda i: probabilities[i], reverse=True)[:k]


def main():
    rng = random.Random(42)
    historical = monte_carlo(1000, 5000, rng)
    top = select_top_markets(historical, 10)
    future = monte_carlo(1000, 5000, rng)
    print("Market    Historical    Future")
    for i in top:
        print(f"{i:6d}    {historical[i]:10.2%}    {future[i]:6.2%}")
    means = [sum(period[i] for i in top) / len(top) for period in (historical, future)]
    print(f"Top 10    {means[0]:10.2%}    {means[1]:6.2%}")


if __name__ == "__main__":
    main()
