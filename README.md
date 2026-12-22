# AI Data Analyzer

<p align="center">
  <strong>Explore data. Discover patterns. Learn the mathematics behind the insights.</strong><br/>
  A Django web application for spreadsheet analysis, data visualization, statistical inference, and linear algebra.
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Django" src="https://img.shields.io/badge/Django-5%2B-092E20?logo=django&logoColor=white">
  <img alt="Pandas" src="https://img.shields.io/badge/Pandas-Data%20Analysis-150458?logo=pandas&logoColor=white">
  <img alt="NumPy" src="https://img.shields.io/badge/NumPy-Numerical%20Computing-013243?logo=numpy&logoColor=white">
  <img alt="Status" src="https://img.shields.io/badge/Status-Under%20development-orange">
</p>

---

## About

**AI Data Analyzer** is a web-based data analysis project built with Python and Django. Its goal is to bring common spreadsheet workflows and educational mathematics tools into one application: users can work with datasets, explore trends, create visualizations, and experiment with statistical and linear-algebra calculations.

This project is actively being developed as a software and data-analysis portfolio project.

## Features

### Data analysis and visualization
- Import spreadsheet data using the Python data ecosystem.
- Explore datasets and perform quick analysis.
- Work with trends and extrapolation.
- Build visualizations with Matplotlib and Seaborn.
- Export selected analysis outputs.

### Statistical inference
The statistical learning area includes workflows for:
- One-sample z and t hypothesis tests.
- Chi-square independence testing.
- p-values and decisions at a selected significance level.
- Confidence intervals.
- Input validation for invalid sample sizes and missing parameters.

### Linear algebra
The linear algebra lab includes matrix operations such as:
- Determinants and inverses.
- Reduced row-echelon form (RREF).
- Additional matrix operations exposed by the application interface.

### Accounts and administration
The application is designed around two access levels:
- **User:** registers and works with their own datasets and analysis history.
- **Admin:** accesses platform administration and user-management functions.

New public registrations are ordinary user accounts; administrative privileges must be assigned by an administrator.

## Technology stack

| Technology | Purpose |
|---|---|
| Python | Application language |
| Django | Web framework, authentication, routing, ORM |
| Pandas | Tabular data handling |
| NumPy | Numerical and matrix operations |
| SciPy | Statistical computation |
| Matplotlib / Seaborn | Data visualization |
| OpenPyXL / xlrd | Excel workbook support |
| SQLite | Local development database |

## Screenshots

Real screenshots from the running application will be added here. Planned captures:

| Login and registration | User workspace |
|---|---|
| *Screenshot coming soon* | *Screenshot coming soon* |

| Admin dashboard | Data visualization |
|---|---|
| *Screenshot coming soon* | *Screenshot coming soon* |

| Statistical inference lab | Linear algebra lab |
|---|---|
| *Screenshot coming soon* | *Screenshot coming soon* |

Screenshots should be stored in `docs/screenshots/`. Only use sanitized sample data and never expose passwords, personal data, API keys, or a real local database.

## Getting started

### Requirements
- Python 3.11 or later recommended.
- pip.
- Windows, macOS, or Linux.

### Installation

```bash
git clone https://github.com/Kalimery/Data_Analyser_App.git
cd Data_Analyser_App

python -m venv venv
```

Activate the environment:

**Windows PowerShell**
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source venv/bin/activate
```

Install dependencies and start Django:

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser.

### Create an administrator

For a new local database, create an administrator account with:

```bash
python manage.py createsuperuser
```

Do not share administrator credentials or commit local database files.

## Run tests

```bash
python manage.py test
```

## Project layout

```text
Data_Analyser_App/
├── analyzer/
│   ├── migrations/
│   ├── static/
│   │   ├── css/
│   │   └── js/
│   ├── templates/
│   ├── academic.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   ├── utils.py
│   └── views.py
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── docs/
│   └── screenshots/
├── manage.py
├── requirements.txt
└── README.md
```

## Security and configuration

- Keep secret keys in environment variables; never commit production secrets.
- Keep `db.sqlite3`, uploaded user data, virtual environments, and generated files out of Git.
- Keep Django's CSRF and authentication protections enabled.
- Enforce access permissions in backend views, not only in the frontend.
- Configure `DJANGO_DEBUG=0`, `DJANGO_SECRET_KEY`, and `DJANGO_ALLOWED_HOSTS` appropriately before deployment.

## Roadmap

- [ ] Publish the cleaned application source (without local database or private user data).
- [ ] Add genuine screenshots and a short demo.
- [ ] Add a sanitized sample workbook for trying the chart workflows.
- [ ] Expand automated tests for data ownership and role permissions.
- [ ] Document deployment and production configuration.
- [ ] Improve accessibility, responsive behavior, and user guidance.

## Author

**Kalimery** · [GitHub profile](https://github.com/Kalimery)

Feedback, bug reports, and suggestions are welcome through GitHub Issues.

---

*An evolving portfolio project focused on Python, Django, data analysis, and applied mathematics.*
