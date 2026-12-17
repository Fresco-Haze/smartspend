from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
from app import db
from app.models import Transaction, User, UserSettings
from app.services.parser import parse_sms
from app.services.categorizer import categorize
from datetime import datetime, timedelta
from functools import wraps

transactions = Blueprint('transactions', __name__)

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated

def record_fuliza(t):
    if t.type != 'fuliza':
        return
    settings = UserSettings.query.filter_by(user_id=t.user_id).first()
    if not settings:
        settings = UserSettings(user_id=t.user_id)
        db.session.add(settings)
    settings.fuliza_used = (settings.fuliza_used or 0) + t.amount

@transactions.route('/dashboard')
@login_required
def dashboard():
    user_id = session['user_id']
    all_transactions = Transaction.query.filter_by(user_id=user_id).order_by(Transaction.date.desc()).all()
    settings = UserSettings.query.filter_by(user_id=user_id).first()

    today = datetime.utcnow().date()
    week_ago = datetime.utcnow() - timedelta(days=7)
    month_ago = datetime.utcnow() - timedelta(days=30)

    spent_today = sum(t.amount for t in all_transactions if t.type == 'sent' and t.date.date() == today)
    spent_week = sum(t.amount for t in all_transactions if t.type == 'sent' and t.date >= week_ago)
    spent_month = sum(t.amount for t in all_transactions if t.type == 'sent' and t.date >= month_ago)

    fuliza_used = settings.fuliza_used or 0 if settings else 0
    fuliza_limit = settings.fuliza_limit or 0 if settings else 0

    return render_template('dashboard.html',
        transactions=all_transactions[:10],
        spent_today=spent_today,
        spent_week=spent_week,
        spent_month=spent_month,
        fuliza_used=fuliza_used,
        fuliza_limit=fuliza_limit
    )

@transactions.route('/parse', methods=['GET', 'POST'])
@login_required
def parse():
    if request.method == 'POST':
        raw = request.form.get('sms_text')
        result = parse_sms(raw)
        if result:
            result['category'] = categorize(result)
            return render_template('parser.html', result=result, raw=raw)
        return render_template('parser.html', error='Could not parse SMS', raw=raw)
    return render_template('parser.html')

@transactions.route('/save', methods=['POST'])
@login_required
def save():
    user_id = session['user_id']
    data = request.form
    raw = (data.get('raw_sms') or '').strip()
    if raw and Transaction.query.filter_by(user_id=user_id, raw_sms=raw).first():
        return redirect(url_for('transactions.dashboard'))

    t = Transaction(
        user_id=user_id,
        amount=float(data.get('amount')),
        type=data.get('type'),
        party=data.get('party'),
        category=data.get('category'),
        date=datetime.strptime(data.get('date'), '%Y-%m-%d %H:%M:%S'),
        raw_sms=raw
    )
    db.session.add(t)
    record_fuliza(t)
    db.session.commit()
    return redirect(url_for('transactions.dashboard'))

@transactions.route('/checker', methods=['GET', 'POST'])
@login_required
def checker():
    if request.method == 'POST':
        amount = float(request.form.get('amount')or 0)
        user_id = session['user_id']
        settings = UserSettings.query.filter_by(user_id=user_id).first()

        week_ago = datetime.utcnow() - timedelta(days=7)
        recent = Transaction.query.filter_by(user_id=user_id).filter(
            Transaction.date >= week_ago,
            Transaction.type.in_(('sent', 'airtime', 'withdrawal'))
        ).all()

        weekly_spend = sum(t.amount for t in recent)
        daily_rate = weekly_spend / 7
        received = Transaction.query.filter_by(user_id=user_id, type='received').order_by(Transaction.date.desc()).all()
        total_in = sum(t.amount for t in received)
        total_out = sum(t.amount for t in Transaction.query.filter(Transaction.user_id == user_id, Transaction.type.in_(('sent', 'airtime', 'withdrawal'))).all())
        balance = total_in - total_out

        days_left = 7
        projected_spend = daily_rate * days_left
        buffer = balance - amount - projected_spend
        threshold = settings.min_balance_threshold or 500.0 if settings else 500.0

        if buffer > threshold * 2:
            status = 'safe'
            message = f'You\'ll have KSh {buffer:.0f} left. You\'re good.'
        elif buffer > threshold:
            status = 'risky'
            message = f'Buying this leaves you KSh {buffer:.0f}. Tight but survivable.'
        elif buffer > 0:
            status = 'terrible'
            message = f'Buying this leaves you KSh {buffer:.0f}. Bold strategy.'
        else:
            status = 'broke'
            message = 'You don\'t have this. Sit down.'

        return render_template('checker.html', status=status, message=message, amount=amount)

    return render_template('checker.html')

@transactions.route('/device')
@login_required
def device():
    user = User.query.get(session['user_id'])
    if not user.api_token:
        user.generate_token()
        db.session.commit()
    return render_template('device.html', token=user.api_token)

@transactions.route('/device/regenerate', methods=['POST'])
@login_required
def regenerate_token():
    user = User.query.get(session['user_id'])
    user.generate_token()
    db.session.commit()
    return redirect(url_for('transactions.device'))

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('X-API-Key')
        if not token:
            return jsonify({'error': 'Missing X-API-Key header'}), 401
        user = User.query.filter_by(api_token=token).first()
        if not user:
            return jsonify({'error': 'Invalid token'}), 401
        request.token_user = user
        return f(*args, **kwargs)
    return decorated

@transactions.route('/api/sms', methods=['POST'])
@token_required
def api_sms_ingest():
    data = request.get_json(silent=True) or {}
    raw = (data.get('sms_text') or '').strip()
    if not raw:
        return jsonify({'error': 'sms_text is required'}), 400

    user = request.token_user

    existing = Transaction.query.filter_by(user_id=user.id, raw_sms=raw).first()
    if existing:
        return jsonify({'status': 'duplicate', 'transaction_id': existing.id}), 200

    result = parse_sms(raw)
    if not result:
        return jsonify({'status': 'unparsed', 'message': 'SMS did not match any known M-Pesa pattern'}), 200

    result['category'] = categorize(result)
    t = Transaction(
        user_id=user.id,
        amount=result['amount'],
        type=result['type'],
        party=result.get('party'),
        category=result['category'],
        date=result['date'],
        raw_sms=raw
    )
    db.session.add(t)
    record_fuliza(t)
    db.session.commit()

    return jsonify({
        'status': 'saved',
        'transaction_id': t.id,
        'amount': t.amount,
        'type': t.type,
        'category': t.category
    }), 201