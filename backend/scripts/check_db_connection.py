from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from app.database import engine

def main():
    try:
        with engine.connect() as connection:
            connection.execute(text('SELECT 1'))
        print('Database connection successful.')
    except DBAPIError as exc:
        state = exc.orig.args[0] if exc.orig.args else 'unknown'
        print(f'Database connection failed (SQLSTATE: {state}).')
        message = str(exc.orig).lower()
        for marker in ('certificate', 'ssl', 'login timeout', '18456', '4060', '10013', '10061', '10060'):
            if marker in message:
                print(f'Diagnostic marker: {marker}')
        raise SystemExit(1) from None
    except Exception:
        print('Database connection failed. Check local configuration, driver and server.')
        raise SystemExit(1) from None

if __name__ == '__main__':
    main()
