from app import db
from datetime import datetime
import secrets

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    api_token = db.Column(db.String(64), unique=True, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    transactions = db.relationship('Transaction', backref='user', lazy=True)
    settings = db.relationship('UserSettings', backref='user', uselist=False)
    def generate_token(self):
        self.api_token = secrets.token_hex(24)
        return self.api_token

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    date = db.Column(db.DateTime, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    type = db.Column(db.String(50), nullable=False)  # 'sent, received, fuliza, airtime, etc.'
    party = db.Column(db.String(120))  
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    raw_sms = db.Column(db.Text)

class Alert(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    type = db.Column(db.String(50), nullable=False)  # 'budget', 'bill', 'custom'
    message = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow) 

class UserSettings(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    min_balance_threshold = db.Column(db.Float, default=500.0)
    monthly_income_estimate = db.Column(db.Float, default=0.0)
    fuliza_limit = db.Column(db.Float, default=0.0)
    fuliza_used = db.Column(db.Float, default=0.0)