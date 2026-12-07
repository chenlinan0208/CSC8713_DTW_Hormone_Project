# Hormone Time Sequences Similarity with DTW

This CSC 8713 project uses dependent dynamic time warping (DTW) to find
the five nearest patients based on synthetic estradiol and progesterone
time sequences. It evaluates how the rate and location of missing query visits
affect recovery of the top five neighbors obtained with complete data.

## Requirements

- Python 3.13.5
- PostgreSQL
- DBeaver or another PostgreSQL client for loading the CSV files

## Setup

From the repository root, create a Python environment and install the dependencies.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

1. Create a PostgreSQL database named `hormone_dtw`.
2. Connect to that database and run `schema.sql`.
3. Import `data/patients.csv` into `public.patients` first.
4. Import `data/measurements.csv` into `public.measurements`. Both CSV files
   have header rows. Map the CSV columns to the corresponding table columns.
5. Check the PostgreSQL connection settings in `database.py`.
   Use the `hormone_dtw` database and your own PostgreSQL username,
   host, and port wherever those settings are specified.
   Keep database passwords out of the source code.

## Run the experiment

Run the following commands from the repository root.

```bash
python experiment.py
python plot_results.py
```

The experiment compares four deletion patterns at 10%, 30%, 50%, and 70%
removal. Candidate trajectories remain complete. Recall@5 is the fraction
of the five complete-data reference neighbors recovered after deletion.

## Experiment outputs

| File | Contents |
| --- | --- |
| `reference_neighbors.csv` | Top-five neighbors computed from complete trajectories |
| `query_results.csv` | Retrieved neighbors and Recall@5 for individual queries |
| `experiment_summary.csv` | Aggregated results by deletion pattern and rate |
| `figure` | Visualization figures |

All patient records and hormone measurements used in this project are synthetic.

## AI Usage

ChatGPT was used to assist with research planning, synthetic data generation, code development, debugging, and documentation. Detailed information about AI assistance and team contributions is provided in the [AI Usage Record](AI_RECORD.md).
