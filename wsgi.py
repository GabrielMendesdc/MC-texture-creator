"""Entrada para servidores de produção (ex.: gunicorn wsgi:app)."""
from app import app, init_app_data

init_app_data()
