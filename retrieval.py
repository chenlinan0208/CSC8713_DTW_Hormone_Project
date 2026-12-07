from statistics import mean, pstdev
from dependent_dtw import dependent_dtw


def standardize_measurements(
    measurements_by_patient: dict[str, list[tuple[int, float, float]]],
) -> dict[str, list[tuple[int, float, float]]]:
    """Standardize each hormone across the complete dataset."""
    all_observations = [
        observation
        for observations in measurements_by_patient.values()
        for observation in observations
    ]
    if not all_observations:
        raise ValueError("No measurements to standardize.")

    estrogen_values = [estrogen for _, estrogen, _ in all_observations]
    progesterone_values = [progesterone for _, _, progesterone in all_observations]

    estrogen_mean = mean(estrogen_values)
    progesterone_mean = mean(progesterone_values)

    # A constant hormone has zero centered values, so use a scale of 1.
    estrogen_scale = pstdev(estrogen_values) or 1.0
    progesterone_scale = pstdev(progesterone_values) or 1.0

    return {
        patient_id: [
            (
                time_point,
                (estrogen - estrogen_mean) / estrogen_scale,
                (progesterone - progesterone_mean) / progesterone_scale,
            )
            for time_point, estrogen, progesterone in observations
        ]
        for patient_id, observations in measurements_by_patient.items()
    }

def find_top_k(
    query_id: str,
    query_observations: list[tuple[int, float, float]],
    candidates: dict[str, list[tuple[int, float, float]]],
    k: int = 5,
) -> list[tuple[str, float]]:
    """Return the closest patients using standardized hormone values."""
    query_sequence = [
        (estrogen, progesterone)
        for _, estrogen, progesterone in query_observations
    ]
    neighbors = []

    for patient_id, observations in candidates.items():
        if patient_id == query_id:
            continue

        # Use only hormone values for DTW, keeping the observation order.
        candidate_sequence = [
            (estrogen, progesterone)
            for _, estrogen, progesterone in observations
        ]
        distance = dependent_dtw(query_sequence, candidate_sequence)
        neighbors.append((patient_id, distance))

    # Break distance ties by patient ID.
    neighbors.sort(key=lambda neighbor: (neighbor[1], neighbor[0]))
    return neighbors[:k]

if __name__ == "__main__":
    example = {
        "P001": [(1, 10.0, 1.0), (2, 30.0, 3.0)],
        "P002": [(1, 10.0, 1.0), (2, 30.0, 3.0)],
        "P003": [(1, 30.0, 3.0), (2, 10.0, 1.0)],
    }

    standardized = standardize_measurements(example)
    neighbors = find_top_k("P001", standardized["P001"], standardized, k=2)

    for rank, (patient_id, distance) in enumerate(neighbors, start=1):
        print(f"{rank}. {patient_id}: distance = {distance:.3f}")