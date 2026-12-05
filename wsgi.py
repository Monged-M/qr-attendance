"""Production entry point: gunicorn wsgi:app

Requires SECRET_KEY in the environment. Creates missing tables on start without touching existing data.
Never seeds demo accounts. Create the first administrator with:
    flask --app wsgi create-user --role admin --name "Course Admin" --email admin@your-university.edu
"""
import os
from pathlib import Path
from app import create_app
from database import init_db

_instance = os.environ.get('INSTANCE_PATH')
app = create_app({'DATABASE': str(Path(_instance) / 'attendance.db')} if _instance else None)
with app.app_context():
    init_db()
