BEGIN;

DROP TABLE public.measurements;
DROP TABLE public.patients;

-- Create the patient table with the name in the second column.
CREATE TABLE public.patients (
    patient_id VARCHAR(20) PRIMARY KEY,
    patient_name TEXT NOT NULL,
    sex VARCHAR(20) NOT NULL,
    age INTEGER NOT NULL CHECK (age >= 0)
);

-- Create the measurements table and link it to patients.
CREATE TABLE public.measurements (
    patient_id VARCHAR(20) NOT NULL
        REFERENCES public.patients(patient_id),
    time_point INTEGER NOT NULL CHECK (time_point >= 1),
    estrogen DOUBLE PRECISION NOT NULL,
    progesterone DOUBLE PRECISION NOT NULL,
    PRIMARY KEY (patient_id, time_point)
);

COMMIT;

