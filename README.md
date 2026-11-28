# Power Apps SQL Server integration

Phase 2 は Python 3.11.15 と既存の `dbo.Tasks` を使用するローカル FastAPI です。起動時にスキーマを変更しません。[セットアップ手順](docs/local-setup.md) を参照してください。

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# .env に DB_PASSWORD を設定する
python -m scripts.check_db_connection
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Swagger UI は http://127.0.0.1:8000/docs 、テストは `python -m pytest -v` です。API は認証なしのためループバックのみで実行し、クラウド公開前に認証とアクセス制御を実装してください。
