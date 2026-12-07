import psycopg


def connect_to_database():
    """Open a connection to the local project database."""
    return psycopg.connect(
        host="localhost",
        port=5432,
        dbname="hormone_dtw",
        user="linanchen",
    )

def load_measurements() -> dict[str, list[tuple[int, float, float]]]:
    """Load each patient's measurements in time order."""
    measurements_by_patient = {}

    with connect_to_database() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT patient_id, time_point, estrogen, progesterone
                FROM public.measurements
                ORDER BY patient_id, time_point
                """
            )

            for patient_id, time_point, estrogen, progesterone in cursor:
                # Keep the original time point for the missing-data experiments.
                measurements_by_patient.setdefault(patient_id, []).append(
                    (time_point, estrogen, progesterone)
                )

    return measurements_by_patient

if __name__ == "__main__":
    with connect_to_database() as connection:
        with connection.cursor() as cursor:
            # Check that both project tables are accessible.
            cursor.execute(
                """
                SELECT
                    current_database(),
                    (SELECT COUNT(*) FROM public.patients),
                    (SELECT COUNT(*) FROM public.measurements)
                """
            )
            database_name, patient_count, measurement_count = cursor.fetchone()

    print(f"Connected to: {database_name}")
    print(f"Patients: {patient_count}")
    print(f"Measurements: {measurement_count}")