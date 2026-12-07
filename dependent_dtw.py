from math import inf, isfinite, sqrt
from typing import Sequence


def dependent_dtw(
    sequence_a: Sequence[Sequence[float]],
    sequence_b: Sequence[Sequence[float]],
) -> float:
    """Compute dependent DTW for two [estrogen, progesterone] sequences."""
    for name, sequence in (("sequence_a", sequence_a),
                           ("sequence_b", sequence_b)):
        if len(sequence) == 0:
            raise ValueError(f"{name} must contain at least one observation.")

        for observation in sequence:
            if len(observation) != 2:
                raise ValueError(
                    f"{name} must have two values per observation."
                )
            if not all(isfinite(value) for value in observation):
                raise ValueError(f"{name} must contain only finite values.")

    rows, columns = len(sequence_a), len(sequence_b)
    cost = [[inf] * (columns + 1) for _ in range(rows + 1)]
    cost[0][0] = 0.0

    for i, (estrogen_a, progesterone_a) in enumerate(sequence_a, start=1):
        for j, (estrogen_b, progesterone_b) in enumerate(sequence_b, start=1):
            # Compute the local cost for the full observation pair.
            local_cost = (
                (estrogen_a - estrogen_b) ** 2
                + (progesterone_a - progesterone_b) ** 2
            )

            # Extend the cheapest shared path to this observation pair.
            cost[i][j] = local_cost + min(
                cost[i - 1][j],
                cost[i][j - 1],
                cost[i - 1][j - 1],
            )

    return sqrt(cost[rows][columns])


if __name__ == "__main__":
    sequence_a = [(0.0, 0.0), (3.0, 4.0)]
    sequence_b = [(0.0, 0.0), (0.0, 0.0), (3.0, 4.0)]
    sequence_c = [(0.0, 0.0), (0.0, 0.0)]

    print(f"Unequal-length alignment: {dependent_dtw(sequence_a, sequence_b):.1f}")
    print(f"Nonzero distance: {dependent_dtw(sequence_a, sequence_c):.1f}")