import os, io, csv, hmac, secrets, sqlite3, time
import decimal
from datetime import date
from decimal import Decimal
from functools import wraps
from flask import Blueprint, request, jsonify, session, redirect, render_template, send_file
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

bp=Blueprint('extras',__name__)
DB=os.getenv('EMI_DB_PATH','/tmp/emi_studio.sqlite3')

def db():
    conn=sqlite3.connect(DB,timeout=10)
    conn.execute('CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY,value TEXT NOT NULL)')
    conn.execute('CREATE TABLE IF NOT EXISTS audit (id INTEGER PRIMARY KEY AUTOINCREMENT, event TEXT, created_at INTEGER)')
    return conn

def audit(event):
    try:
        with db() as conn: conn.execute('INSERT INTO audit(event,created_at) VALUES (?,?)',(event,int(time.time())))
    except sqlite3.Error:
        from flask import current_app
        current_app.logger.warning('Audit database unavailable for %s', event)

def authorized():
    return bool(session.get('admin'))

def require_admin(f):
    @wraps(f)
    def inner(*a,**kw):
        if not authorized(): return jsonify(error='Admin login required'),401
        return f(*a,**kw)
    return inner

@bp.post('/api/prepayment')
def prepayment():
    data=request.get_json(silent=True) or {}
    try:
        p=Decimal(str(data['principal'])); rate=Decimal(str(data['annual_rate'])); years=Decimal(str(data['years'])); extra=Decimal(str(data.get('extra_monthly',0))); lump=Decimal(str(data.get('lump_sum',0))); at=int(data.get('lump_month',1))
        n=int((years*12).to_integral_value())
        def month_number(value):
            try:
                return date.fromisoformat(str(value)).year * 12 + date.fromisoformat(str(value)).month
            except (ValueError, TypeError):
                raise ValueError('Enter valid prepayment dates (YYYY-MM-DD).')
        if data.get('loan_start_date'):
            start = month_number(data['loan_start_date'])
            if data.get('extra_start_date'):
                extra_at = month_number(data['extra_start_date']) - start + 1
            else:
                extra_at = 1
            if data.get('lump_date'):
                at = month_number(data['lump_date']) - start + 1
        else:
            extra_at = 1
        if not (1 <= extra_at <= n and 1 <= at <= n):
            raise ValueError('Prepayment dates must be within the loan tenure.')
        if not (1<=p<=1000000000 and 0<=rate<=50 and 1<=n<=480 and 0<=extra<=1000000000 and 0<=lump<=1000000000 and 1<=at<=n): raise ValueError('Values out of range')
        frequency = data.get('extra_frequency', 'monthly')
        if frequency not in ('monthly','quarterly','half_yearly'):
            raise ValueError('Invalid payment frequency.')
        interval = {'monthly':1,'quarterly':3,'half_yearly':6}[frequency]
        r=rate/1200
        emi=p/n if r==0 else p*r*(1+r)**n/((1+r)**n-1)
        def simulate(use_extra):
            bal=p; interest_total=Decimal(0); rows=[]
            for m in range(1,n+1):
                interest=bal*r; interest_total+=interest
                due=bal+interest
                pay=min(due,emi+(extra if use_extra and m>=extra_at and (m-extra_at)%interval==0 else 0)+(lump if use_extra and m==at else 0))
                bal=max(Decimal(0),due-pay)
                rows.append({'month':m,'payment':round(float(pay),2),'interest':round(float(interest),2),'balance':round(float(bal),2)})
                if bal<=Decimal('0.0000001'): break
            return {'months':len(rows),'interest':round(float(interest_total),2),'total_paid':round(float(p+interest_total),2),'schedule':rows}
        original=simulate(False); modified=simulate(True)
        audit('prepayment_calculated')
        return jsonify(emi=round(float(emi),2),original=original,with_prepayment=modified,interest_saved=round(original['interest']-modified['interest'],2),months_saved=original['months']-modified['months'])
    except (KeyError,ValueError,ArithmeticError,TypeError,OverflowError,decimal.InvalidOperation) as exc:
        return jsonify(error=str(exc) if isinstance(exc, ValueError) else 'Invalid prepayment parameters'),400

@bp.post('/api/report.pdf')
def report():
    data=request.get_json(silent=True) or {}
    # Recalculate server-side rather than trusting client figures.
    with bp_app().test_request_context('/api/prepayment',method='POST',json=data):
        result=prepayment()
    if isinstance(result,tuple): return result
    result=result.get_json()
    buf=io.BytesIO(); doc=SimpleDocTemplate(buf,pagesize=(595,842),leftMargin=42,rightMargin=42,topMargin=42,bottomMargin=42)
    styles=getSampleStyleSheet(); story=[Paragraph('EMI Studio | Loan Repayment Report',styles['Title']),Spacer(1,15),Paragraph('Illustrative estimate | INR | Fixed-rate monthly reducing balance',styles['Normal']),Spacer(1,16)]
    pairs=[('Loan amount',data['principal']),('Annual interest (%)',data['annual_rate']),('Tenure (years)',data['years']),('Extra monthly payment',data.get('extra_monthly',0)),('One-time prepayment',data.get('lump_sum',0)),('Prepayment month',data.get('lump_month',1)),('Loan start date',data.get('loan_start_date','Not specified')),('Recurring prepayment begins',data.get('extra_start_date','Month 1')),('Recurring frequency',data.get('extra_frequency','monthly')),('Lump sum payment date',data.get('lump_date','As selected month')),('Regular monthly EMI',result['emi']),('Interest without prepayment',result['original']['interest']),('Interest with prepayment',result['with_prepayment']['interest']),('Interest saved',result['interest_saved']),('Months saved',result['months_saved'])]
    t=Table([['Metric','Value']]+[[str(a),str(b)] for a,b in pairs],colWidths=[300,195]);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#173a76')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#eef3fc')]),('BOTTOMPADDING',(0,0),(-1,-1),9),('TOPPADDING',(0,0),(-1,-1),9)]));story.append(t)
    story.extend([Spacer(1,20),Paragraph('Prepayment amortization schedule',styles['Heading2'])]); rows=[['Month','Payment','Interest','Balance']]+[[str(r['month']),f"{r['payment']:.2f}",f"{r['interest']:.2f}",f"{r['balance']:.2f}"] for r in result['with_prepayment']['schedule']]
    schedule=Table(rows,colWidths=[65,145,145,140],repeatRows=1);schedule.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#173a76')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTSIZE',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),5),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f3f6fc')])]));story.append(schedule)
    story.extend([Spacer(1,12),Paragraph('Excludes fees, taxes, insurance, penalties and rate changes. Not a lender quote.',styles['Italic'])]);doc.build(story);buf.seek(0)
    audit('pdf_generated')
    return send_file(buf,mimetype='application/pdf',as_attachment=True,download_name='emi-report.pdf')

def bp_app():
    from flask import current_app
    return current_app._get_current_object()

@bp.get('/admin')
def admin_page(): return render_template('admin.html')

@bp.post('/api/admin/login')
def login():
    password=os.getenv('ADMIN_PASSWORD')
    supplied=str((request.get_json(silent=True) or {}).get('password',''))
    if not password: return jsonify(error='ADMIN_PASSWORD must be configured'),503
    if not hmac.compare_digest(supplied,password): return jsonify(error='Invalid credentials'),401
    session.clear();session['admin']=True;audit('admin_login');return jsonify(ok=True)

@bp.post('/api/admin/logout')
def logout(): session.clear();return jsonify(ok=True)

@bp.get('/api/admin/dashboard')
@require_admin
def dashboard():
    with db() as conn:
        events=dict(conn.execute('SELECT event,COUNT(*) FROM audit GROUP BY event').fetchall())
        settings=dict(conn.execute('SELECT key,value FROM settings').fetchall())
    return jsonify(events=events,settings=settings)

@bp.post('/api/admin/settings')
@require_admin
def settings():
    values=request.get_json(silent=True) or {}
    allowed={'site_title','support_email','announcement'}
    if not isinstance(values,dict) or any(k not in allowed or not isinstance(v,str) or len(v)>200 for k,v in values.items()):return jsonify(error='Invalid settings'),400
    with db() as conn:
        for k,v in values.items(): conn.execute('INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value',(k,v))
    audit('settings_updated');return jsonify(ok=True)

@bp.get('/api/settings')
def public_settings():
    with db() as conn: settings=dict(conn.execute('SELECT key,value FROM settings').fetchall())
    return jsonify(settings=settings)
