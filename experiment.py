from retrieval import find_top_k, standardize_measurements
from random import Random
from csv import DictWriter
from statistics import mean, stdev


def build_reference_neighbors(
    standardized: dict[str, list[tuple[int, float, float]]],
    k: int = 5,
) -> dict[str, list[str]]:
    """Build a reference list for each patient using complete sequences."""
    reference_neighbors = {}

    for patient_id, observations in standardized.items():
        neighbors = find_top_k(patient_id, observations, standardized, k=k)
        reference_neighbors[patient_id] = [
            neighbor_id for neighbor_id, _ in neighbors
        ]

    return reference_neighbors

def simulate_missing(
    observations: list[tuple[int, float, float]],
    missing_rate: float,
    position: str,
    seed: int = 42,
) -> list[tuple[int, float, float]]:
    """Remove whole observations while preserving their original order."""
    if not observations:
        raise ValueError("The sequence must contain at least one observation.")
    if not 0 <= missing_rate < 1:
        raise ValueError("The missing rate must be in [0, 1).")
    if position not in ("head", "middle", "tail", "random"):
        raise ValueError(f"Unknown missing position: {position}")

    total = len(observations)
    remove_count = min(round(total * missing_rate), total - 1)

    if remove_count == 0:
        return observations.copy()

    if position == "head":
        return observations[remove_count:]
    if position == "middle":
        start = (total - remove_count) // 2
        return observations[:start] + observations[start + remove_count:]
    if position == "tail":
        return observations[:total - remove_count]

    # Sample distinct positions so exactly remove_count observations are removed.
    removed_indices = set(Random(seed).sample(range(total), remove_count))
    return [
        observation
        for index, observation in enumerate(observations)
        if index not in removed_indices
    ]

def evaluate_query(
    query_id: str,
    standardized: dict[str, list[tuple[int, float, float]]],
    references: dict[str, list[str]],
    missing_rate: float,
    position: str,
    seed: int = 42,
) -> tuple[list[str], float]:
    """Return the retrieved IDs and recall for one missing-data query."""
    reference_ids = references[query_id]

    sparse_query = simulate_missing(
        standardized[query_id], missing_rate, position, seed=seed
    )
    neighbors = find_top_k(
        query_id, sparse_query, standardized, k=len(reference_ids)
    )
    retrieved_ids = [patient_id for patient_id, _ in neighbors]
    recovered_count = len(set(retrieved_ids) & set(reference_ids))

    return retrieved_ids, recovered_count / len(reference_ids)

def run_missing_experiments(standardized, references):
    """Return mean recall for each missing position and rate."""
    summary = []
    query_results = []

    for position in ("head", "middle", "tail", "random"):
        for missing_percent in (10, 30, 50, 70):
            repeats = 5 if position == "random" else 1
            repeat_means = []

            for repeat in range(repeats):
                rng = Random(42 + repeat)
                query_scores = []

                for query_id in sorted(standardized):
                    # Give each query its own reproducible deletion seed.
                    deletion_seed = rng.randrange(2**32)
                    retrieved_ids, recall = evaluate_query(
                        query_id,
                        standardized,
                        references,
                        missing_percent / 100,
                        position,
                        seed=deletion_seed,
                    )
                    query_scores.append(recall)

                    reference_ids = references[query_id]
                    retrieved_set = set(retrieved_ids)
                    matched_ids = [
                        patient_id
                        for patient_id in reference_ids
                        if patient_id in retrieved_set
                    ]

                    query_results.append({
                        "query_id": query_id,
                        "position": position,
                        "missing_percent": missing_percent,
                        "repeat": repeat + 1,
                        "deletion_seed": deletion_seed if position == "random" else "",
                        "reference_top5": " | ".join(reference_ids),
                        "retrieved_top5": " | ".join(retrieved_ids),
                        "matched_top5": " | ".join(matched_ids),
                        "matched_count": len(matched_ids),
                        "recall_at_5": recall,
                    })

                repeat_means.append(mean(query_scores))

            summary.append({
                "position": position,
                "missing_percent": missing_percent,
                "mean_recall_at_k": mean(repeat_means),
                "repeat_sd": stdev(repeat_means) if repeats > 1 else "",
                "repeats": repeats,
                "queries_per_repeat": len(standardized),
            })

            print(
                f"{position:>6} {missing_percent:>2}%: "
                f"mean recall = {mean(repeat_means):.3f}",
                flush=True,
            )

    return summary, query_results


if __name__ == "__main__":
    from database import load_measurements

    measurements = load_measurements()
    k = 5

    if len(measurements) <= k:
        raise SystemExit("Top-5 retrieval requires at least 6 patients.")

    standardized = standardize_measurements(measurements)

    print("Building reference neighbors...", flush=True)
    references = build_reference_neighbors(standardized, k=k)
    print(f"Reference lists built: {len(references)}", flush=True)

    reference_rows = [
        {
            "query_id": query_id,
            **{
                f"rank_{rank}": neighbor_id
                for rank, neighbor_id in enumerate(references[query_id], start=1)
            },
        }
        for query_id in sorted(references)
    ]

    summary, query_results = run_missing_experiments(standardized, references)

    for output_path, rows in (
        ("reference_neighbors.csv", reference_rows),
        ("query_results.csv", query_results),
        ("experiment_summary.csv", summary),
    ):
        with open(output_path, "w", newline="", encoding="utf-8") as output:
            writer = DictWriter(output, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

        print(f"Saved {len(rows)} rows to {output_path}")