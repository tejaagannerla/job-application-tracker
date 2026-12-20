# Job Application Tracker

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-database-003B57?logo=sqlite&logoColor=white)
![Tests](https://img.shields.io/badge/tests-unittest-blue)

A command-line job application tracker built with Python and SQLite. It helps
freshers keep applications, assessments, interviews and deadlines organised
without relying on a spreadsheet.

## Features

- Add applications with company, role, location, status and deadline
- Track the full pipeline: saved, applied, assessment, interview, offer,
  rejected and withdrawn
- Search by company, role or location
- Filter applications by status
- Update or delete records safely by ID
- View pipeline statistics
- Export all applications to CSV
- Store data locally in SQLite

## Quick start

```bash
git clone https://github.com/tejaagannerla/job-application-tracker.git
cd job-application-tracker

python tracker.py add "Example AI" "Generative AI Engineer" \
  --location Hyderabad --status applied --deadline 2026-12-31

python tracker.py list
python tracker.py update 1 assessment
python tracker.py list --status assessment
python tracker.py stats
python tracker.py export applications.csv
```

By default, data is stored in `applications.db`. Use another database with:

```bash
python tracker.py --db my-jobs.db list
```

## Example workflow

```text
$ python tracker.py add "Example AI" "Generative AI Engineer" --location Hyderabad
Added application #1: Example AI - Generative AI Engineer

$ python tracker.py update 1 interview
Application #1 moved to interview.

$ python tracker.py stats
saved: 0
applied: 0
assessment: 0
interview: 1
offer: 0
rejected: 0
withdrawn: 0
total: 1
```

## Database design

The `applications` table stores the company, role, location, pipeline status,
application date, deadline, job link, notes and timestamps. A SQL `CHECK`
constraint prevents invalid statuses from being stored.

## Run the tests

```bash
python -m unittest discover -s tests -v
```

## Project structure

```text
job-application-tracker/
├── tracker.py
└── tests/
    └── test_tracker.py
```

## Future improvements

- Deadline reminders
- Follow-up date tracking
- Import applications from CSV
- A Flask or React dashboard with pipeline charts

## Author

**Gannerla Nikhil Teja** · [GitHub](https://github.com/tejaagannerla) ·
[LinkedIn](https://www.linkedin.com/in/tejaa-gannerla-20250930)
