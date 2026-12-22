# AI Data Analyzer

<p align="center">
  <strong>Turn spreadsheets into insights.</strong><br/>
  A web application project for exploring datasets, performing statistical analysis, and creating visualizations.
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Django" src="https://img.shields.io/badge/Django-Web%20Framework-092E20?logo=django&logoColor=white">
  <img alt="Status" src="https://img.shields.io/badge/Status-In%20development-orange">
  <img alt="License" src="https://img.shields.io/badge/License-To%20be%20defined-lightgrey">
</p>

---

## Overview

**AI Data Analyzer** is a Django-based data-analysis application intended to make spreadsheet exploration more accessible. The project brings together dataset upload, exploratory analysis, statistical learning tools, and chart creation in one interface.

This repository is being prepared as a development portfolio project. Features and screenshots will be documented against the actual source code as the application evolves.

## Project goals

- Make it easier to inspect and understand tabular datasets.
- Generate clear charts from uploaded Excel/CSV data.
- Provide educational statistical inference workflows.
- Offer a linear algebra workspace for common matrix and vector operations.
- Separate ordinary user access from administrator capabilities.
- Keep the application maintainable, secure, and straightforward to run locally.

## Feature areas

| Area | Scope |
|---|---|
| Accounts | Registration, login, logout, and two access levels: **Admin** and **User** |
| Dataset workflow | Upload and explore spreadsheet data |
| Visualization | Create charts such as bar, line, pie, histogram, and scatter plots |
| Statistical inference | Hypothesis testing, p-values, confidence intervals, and interpretation |
| Linear algebra | Matrix/vector calculations and step-by-step learning workflows |
| Administration | User oversight and platform-level monitoring |

> **Note:** This README describes the project's intended feature areas. Please refer to the running application and source code for the current implementation status; this repository is still being populated and verified.

## Screenshots

Screenshots will be added here after capturing the current application UI. The planned gallery includes:

| Screen | Preview |
|---|---|
| Sign in / Sign up | *Screenshot to be added* |
| User dashboard | *Screenshot to be added* |
| Admin dashboard | *Screenshot to be added* |
| Dataset upload and preview | *Screenshot to be added* |
| Charts and visualizations | *Screenshot to be added* |
| Statistics and linear algebra labs | *Screenshot to be added* |

Recommended location: `docs/screenshots/`. Use real screenshots from the running application; do not include sample credentials, private datasets, API keys, or personal information.

## Technology

The project is based on **Python and Django**. The exact dependency versions and supporting libraries will be documented from `requirements.txt` once the application source is added to this repository.

## Run locally

These instructions assume the project source and a `requirements.txt` file are present in the repository.

```bash
# Clone the repository
git clone https://github.com/Kalimery/Data_Analyser_App.git
cd Data_Analyser_App

# Create and activate a virtual environment
python -m venv venv

# Windows PowerShell
.\venv\Scripts\Activate.ps1

# macOS / Linux
source venv/bin/activate

# Install dependencies
python -m pip install -r requirements.txt

# Apply database migrations
python manage.py migrate

# Start the development server
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

### Create an administrator account

For a fresh local database, create your own administrator account:

```bash
python manage.py createsuperuser
```

Never publish passwords, secret keys, production database files, or real user data.

## Repository structure

The final structure will be documented after the complete application source is committed. A suggested layout for project documentation and screenshots is:

```text
Data_Analyser_App/
├── docs/
│   └── screenshots/
├── README.md
├── .gitignore
├── requirements.txt
└── manage.py
```

## Security notes

- Keep `.env` files and credentials out of version control.
- Use environment variables for secret configuration.
- Do not commit local SQLite databases containing user information.
- Enforce authorization on the server, not only by hiding UI elements.
- Use Django's password hashing and CSRF protection.

## Roadmap

- [ ] Publish and verify the complete Django source code.
- [ ] Capture and add real application screenshots.
- [ ] Document the actual data import and analysis workflow.
- [ ] Add automated tests for authentication, permissions, and analysis.
- [ ] Add a reproducible setup guide and sample dataset.
- [ ] Document deployment configuration and production security.

## Contributing

Issues and suggestions are welcome. If you find a bug or have an improvement idea, please open an issue with steps to reproduce and, where possible, a small sanitized example dataset.

## Author

**Kalimery** — [GitHub profile](https://github.com/Kalimery)

---

*Built as a learning and portfolio project. Features, documentation, and screenshots will be updated as development progresses.*
