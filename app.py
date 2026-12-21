import os
from decimal import Decimal, InvalidOperation
from flask import Flask, render_template, request, jsonify
from werkzeug.exceptions import HTTPException
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", os.urandom(32))
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "0") == "1")
from extra import bp
app.register_blueprint(bp)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024

@app.errorhandler(429)
def too_many_requests(error):
    return jsonify(error='Too many calculations. Please wait about a minute and try again.'), 429

@app.errorhandler(413)
def too_large(error):
    return jsonify(error='Request too large.'), 413

@app.errorhandler(500)
def internal_error(error):
    if request.path.startswith('/api/'):
        app.logger.exception('API request failed: %s', request.path)
        return jsonify(error='Calculation service encountered an error. Check server logs.'), 500
    return error

limiter = Limiter(get_remote_address, app=app, default_limits=['120 per minute'], storage_uri=os.getenv('RATELIMIT_STORAGE_URI', 'memory://'))

@app.get('/')
def index():
    return render_template('index.html')

@app.get('/api/version')
def version():
    return jsonify(version='emi-studio-2026-12-19-v3', prepayment=True)

@app.after_request
def no_cache(response):
    if response.mimetype == 'text/html' or request.path.startswith('/api/'):
        response.headers['Cache-Control'] = 'no-store, max-age=0'
    return response

@app.get('/health')
def health():
    return jsonify(status='ok')

@app.post('/api/calculate')
@limiter.limit('30 per minute')
def calculate():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error='Provide a JSON object.'), 400
    try:
        kind = data.get('loan_type', 'home')
        if kind not in ('home', 'car', 'personal', 'education', 'business', 'other'):
            raise ValueError('Invalid loan type.')
        p = Decimal(str(data['principal']))
        annual = Decimal(str(data['annual_rate']))
        years = Decimal(str(data['years']))
        if not (Decimal('1') <= p <= Decimal('1000000000')):
            raise ValueError('Loan amount must be between 1 and 1,000,000,000.')
        if not (Decimal('0') <= annual <= Decimal('50')):
            raise ValueError('Annual interest must be between 0% and 50%.')
        if not (Decimal('0.0833333333') <= years <= Decimal('40')):
            raise ValueError('Tenure must be between 1 month and 40 years.')
        months = int((years * 12).to_integral_value())
        if months < 1:
            raise ValueError('Tenure must be at least 1 month.')
        rate = annual / Decimal('1200')
        if rate == 0:
            emi = p / months
        else:
            factor = (1 + rate) ** months
            emi = p * rate * factor / (factor - 1)
        balance = p
        schedule = []
        total_interest = Decimal(0)
        for month in range(1, months + 1):
            interest = balance * rate
            payment = min(emi, balance + interest)
            principal_paid = payment - interest
            balance = max(Decimal(0), balance - principal_paid)
            total_interest += interest
            schedule.append({'month': month, 'payment': round(float(payment), 2), 'principal': round(float(principal_paid), 2), 'interest': round(float(interest), 2), 'balance': round(float(balance), 2)})
        return jsonify(loan_type=kind, principal=round(float(p), 2), annual_rate=float(annual), months=months, emi=round(float(emi), 2), total_interest=round(float(total_interest), 2), total_payment=round(float(p + total_interest), 2), schedule=schedule)
    except (KeyError, InvalidOperation, ValueError, OverflowError, TypeError, ZeroDivisionError) as exc:
        return jsonify(error=str(exc) if isinstance(exc, ValueError) else 'Invalid numeric input.'), 400

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=int(os.getenv('PORT','5055')), debug=False)
