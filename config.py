import os
import secrets


def load_secret_key():
    key = os.environ.get('SECRET_KEY')
    if key:
        return key
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance')
    path = os.path.join(folder, 'secret_key')
    os.makedirs(folder, exist_ok=True)
    if not os.path.exists(path):
        with open(path, 'w') as f:
            f.write(secrets.token_hex(32))
    with open(path) as f:
        return f.read().strip()

class Config:
    SECRET_KEY = load_secret_key()
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///smartspend.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False