# CHUS — Church Weekly Cash Book

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-4.2-092E20?logo=django&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

**CHUS** (*Caisse Hebdomadaire de l'Unité Spirituelle*) is a financial management system for churches.
Treasurers record income (offerings, tithes, rent…) and expenses (electricity, transport, salaries…),
validate each entry, and generate signed PDF reports for any period.

## Features

- **User accounts** — sign-up, login, profile, password change and email-based reset
- **Church management** — create and list churches
- **Income** — record receipts by type in **USD** and **CDF**
- **Expenses** — record spending by category in USD and CDF
- **Validation workflow** — every entry moves through *Pending → Approved / Rejected*
- **PDF reports** — daily, weekly, monthly and yearly reports with logo and signature

## Tech stack

| Layer | Tools |
| --- | --- |
| Backend | Django 4.2, python-decouple |
| Database | SQLite (development) |
| Reports | ReportLab, Pillow |
| Frontend | Bootstrap, Chart.js |

## Getting started

```bash
git clone https://github.com/DestinBir/CHUS.git
cd CHUS
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then fill in your own values
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000.

## Configuration

All secrets are read from environment variables (or a `.env` file) — see [`.env.example`](.env.example).

| Variable | Description |
| --- | --- |
| `SECRET_KEY` | Django secret key (required in production) |
| `DEBUG` | `True` for development, `False` in production |
| `ALLOWED_HOSTS` | Comma-separated host names |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | SMTP settings for password-reset emails |

## Usage

1. Sign in at `/admin` with the superuser and create churches.
2. Users register at `/user/signup`.
3. Income and expenses are managed from `/manager/`.

## Project structure

```
main/       Django project settings and URLs
manager/    Churches, income, expenses, validation and PDF reports
user/       Custom user model and authentication views
static/     CSS, JS, fonts and images
```

## License

Released under the [MIT License](LICENSE).

## Author

**Destin Biringanine** — [GitHub](https://github.com/DestinBir) · [Code Growth Alive](https://codegrowthalive.com)
