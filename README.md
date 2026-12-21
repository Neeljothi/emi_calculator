# EMI Studio
Responsive Python Flask EMI calculator for home, car, personal, education, business and other loans.

## Local setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://localhost:5055

## Docker deployment
```bash
docker build -t emi-studio .
docker run --rm -p 8000:8000 emi-studio
```
Open http://localhost:8000

## Production considerations
- Put behind HTTPS reverse proxy/load balancer, configure host restrictions and request logging.
- Set `RATELIMIT_STORAGE_URI=redis://...` for shared rate limits across replicas; in-memory is per-process.
- Pin and scan dependencies before release; use automated CI tests, monitoring and backups for any added persistent data.
- Financial outputs are estimates using a fixed nominal annual rate divided by 12, monthly reducing balance, no fees or prepayments. Tenure is rounded to nearest month.
- No personal information is stored by this app.

## Added features
- Prepayment calculator: recurring extra payment, one-time payment at a chosen month, interest savings and shortened tenure (EMI held constant).
- PDF report: calculated server-side, includes amortization schedule.
- Admin dashboard at `/admin`: password login, usage counters and site settings stored in SQLite. Settings are exposed at `/api/settings` for future frontend integration.
- Set `ADMIN_PASSWORD` to a strong random value and `SECRET_KEY` to a persistent random secret before deployment. Set `COOKIE_SECURE=1` behind HTTPS. Set `EMI_DB_PATH` to a persistent writable volume path; `/tmp` is ephemeral.
- For public production deployment add CSRF protection, login throttling, secure reverse-proxy configuration, centralized session storage and a durable database. Do not expose admin publicly before these controls are implemented.

- Interactive-result pie chart (CSS conic-gradient) visualizes principal versus interest; updates on every EMI calculation.

## Website navigation and loan education
- Responsive menu: Calculator, Prepayment, Loan Types, FAQs, Admin.
- Six loan descriptions with clearly marked **illustrative** default annual rates (not live quotes): home 8.5%, car 9%, personal 12%, education 9.5%, business 11%, other 10%.
- Tenure inputs now accept whole years plus 0–11 additional months. For example 5 years + 6 months = 66 monthly installments.
- FAQs explain EMI, prepayment, fees, reports, and the illustrative rates.

## Public launch checklist
This project is a deployable prototype, not a certified production financial service. Before exposing it publicly: enforce HTTPS and `COOKIE_SECURE=1`, use persistent `SECRET_KEY` and `ADMIN_PASSWORD`, implement CSRF protection and login throttling, use a persistent database and shared rate-limit storage, run end-to-end browser tests, and add monitoring and deployment security checks.

## IMPORTANT: Resolving the old error message
The text `Server returned an invalid response. Restart the Flask application and reload this page.` does **not** exist in this build. If you still see it, an older application instance or cached page is being served.

1. Stop all old Python Flask/Gunicorn processes or close their terminals.
2. Extract this ZIP into a **new folder**, not on top of the old one.
3. Run `pip install -r requirements.txt` and then `python app.py` from the folder containing `app.py`.
4. Open **http://127.0.0.1:5055/** (note port 5055, not 5000).
5. Confirm the header says `Build: emi-studio-2026-12-19-v3`.
6. Visit **http://127.0.0.1:5055/api/version** and confirm `prepayment: true`.
7. If port 5055 is occupied, set `PORT=5056` (macOS/Linux: `PORT=5056 python app.py`, PowerShell: `$env:PORT=5056; python app.py`) and open that port.

The old message indicates an outdated frontend, not proof of a failed EMI formula.

## Dated prepayments and repayment graph
- Select a **loan start date**, a **recurring extra-payment start date**, and a **one-time lump-sum payment date**. Dates map to monthly installments by calendar month; day-of-month is not used for daily interest accrual.
- The prepayment engine applies recurring extra payments from the selected month and the lump sum in the selected month. Dates must fall within the loan tenure.
- The monthly repayment schedule now includes a responsive SVG line graph of outstanding loan balance by month, updated automatically when the base EMI inputs change.
- PDF reports include the selected prepayment dates. Calculations assume a fixed nominal annual interest rate and monthly reducing balance.

## Quarterly, half-yearly, filtering, and sharing
- Recurring extra payments support monthly (1 month), quarterly (3 months), and half-yearly (6 months), starting at the selected date. The amount is applied once per selected interval, not multiplied by the number of months.
- The prepayment grouped bar chart shows total payments made per year and cumulative interest saved relative to the original loan, using the same monetary scale. The base EMI schedule chart shows annual EMI payments.
- Year-wise schedule filter selects installments 1-12, 13-24, etc. The CSV download continues to export the full schedule.
- Share buttons use the Web Share API when available, clipboard on secure origins, or a copyable prompt fallback. They share calculation summaries, not user-identifying information.

## Latest UI refinement
Removed the uninformative annual EMI payments bar graph from the monthly repayment schedule. The year-wise schedule filter and the prepayment comparison bar graph remain.
