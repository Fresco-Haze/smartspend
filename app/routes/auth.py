from flask import Blueprint, render_template, request, redirect, url_for, session
from app import db 
from app.models import User, UserSettings
from werkzeug.security import generate_password_hash, check_password_hash

auth = Blueprint('auth', __name__)

@auth.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('transactions.dashboard'))
    return redirect(url_for('auth.login'))

@auth.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        #confirm_password = request.form['confirm_password']

       #if password != confirm_password:
           # return render_template('register.html', error='Passwords do not match.')

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return render_template('register.html', error='Email already registered.')

        hashed_password = generate_password_hash(password)
        new_user = User(email=email, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()

        # Create default settings for the new user
        user_settings = UserSettings(user_id=new_user.id)
        db.session.add(user_settings)
        db.session.commit()

        session['user_id'] = new_user.id
        return redirect(url_for('transactions.dashboard'))

    return render_template('register.html')

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            return redirect(url_for('transactions.dashboard'))
        else:
            return render_template('login.html', error='Invalid email or password.')

    return render_template('login.html')

@auth.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('auth.login'))
