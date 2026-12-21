# EMI Studio: GitHub-ready package

This package contains TWO independently deployable versions:

1. **Python Flask** at repository root (`app.py`, `extra.py`, `templates/`, `tests/`). Deploy as a **Render Web Service**, not GitHub Pages. This is the older Python version and still includes prepayment and admin features.
2. **Static EMI-only** in `github-pages/` (`index.html`, `style.css`, `script.js`). This matches the later decision to remove prepayment. Deploy to **GitHub Pages** or **Cloudflare Pages**.

## Upload to GitHub
Create a new repository and upload the *contents* of this folder at its root. Do not commit `.env` or SQLite databases.

## GitHub Pages (static EMI-only)
In repository Settings > Pages, select Deploy from a branch, branch `main`, folder `/docs`. The `docs/` directory is already included and contains the static EMI-only website. Cloudflare Pages can instead use root directory `github-pages` and output directory `.`.

## Render Python Web Service
Connect this repository; root directory blank; build command `pip install -r requirements.txt`; start command `gunicorn --bind 0.0.0.0:$PORT app:app`; health check `/health`. Set `SECRET_KEY`, `ADMIN_PASSWORD`, `COOKIE_SECURE=1` in Render environment. The `render.yaml` blueprint is included.

## Local Python run
`python -m pip install -r requirements.txt` then `python app.py`; open http://127.0.0.1:5055.

## Before public launch
The Flask app is a legacy prototype, not a security-audited production release. Review CSRF protection, login throttling, database persistence, rate-limit storage and browser tests before exposing admin publicly.
