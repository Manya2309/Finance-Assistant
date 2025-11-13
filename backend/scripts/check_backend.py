"""Simple backend health/data checker.
Run with the backend venv python:
.\venv_backend\Scripts\python.exe scripts\check_backend.py
"""
import httpx
import os

BASE = os.environ.get('BACKEND_URL', 'http://127.0.0.1:8000')

def main():
    print('Checking backend at', BASE)
    try:
        r = httpx.get(BASE + '/health', timeout=5.0)
        print('health:', r.status_code, r.text)
    except Exception as e:
        print('health request failed:', e)

    try:
        r = httpx.get(BASE + '/api/financial-data?user_id=1010101010', timeout=10.0)
        print('/api/financial-data status:', r.status_code)
        print(r.text[:2000])
    except Exception as e:
        print('/api/financial-data request failed:', e)


if __name__ == '__main__':
    main()
