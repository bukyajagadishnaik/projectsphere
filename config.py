import os
import tempfile

class Config:
    is_vercel = os.environ.get('VERCEL') == '1'
    secret_key = os.environ.get('SECRET_KEY')
    if is_vercel and not secret_key:
        raise RuntimeError('Set SECRET_KEY in the Vercel project environment.')
    SECRET_KEY = secret_key or 'development-only-secret-key'

    database_url = (
        os.environ.get('DATABASE_URL')
        or os.environ.get('POSTGRES_URL')
        or os.environ.get('POSTGRES_PRISMA_URL')
    )
    if is_vercel and not database_url:
        raise RuntimeError('Set DATABASE_URL or POSTGRES_URL to a persistent PostgreSQL database.')
    if database_url:
        if database_url.startswith('postgres://'):
            database_url = database_url.replace('postgres://', 'postgresql://', 1)
    else:
        database_url = 'sqlite:///' + os.path.join(tempfile.gettempdir(), 'projectsphere.db')
    SQLALCHEMY_DATABASE_URI = database_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    ENABLE_DEMO_ACCOUNTS = os.environ.get(
        'ENABLE_DEMO_ACCOUNTS', 'false' if is_vercel else 'true'
    ).lower() in {'1', 'true', 'yes'}