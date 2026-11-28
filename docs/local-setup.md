# ローカルセットアップ

Python 3.11.15、SQL Server、ODBC Driver 18 を用意します。既存の `dbo.Tasks` を使用します。

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

`.env` の DB_PASSWORD をローカルで設定し、チャットやログに記載しないでください。

```powershell
python -m scripts.check_db_connection
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
python -m pytest -v
```

実 DB の統合テストは ` $env:RUN_DB_INTEGRATION = '1' ` を設定して pytest を実行します。テスト自身が作成した行を削除します。中断時は残る場合があるため `integration-` で始まるテスト行を確認してください。

`/health`, `/health/db`, `/docs`, `/openapi.json` を `http://127.0.0.1:8000` で利用できます。API は認証がないためローカル専用です。Cloud Run へのデプロイ前に認証とアクセス制御を実装してください。ローカルの TrustServerCertificate=yes はクラウド用設定に流用せず証明書検証を設定してください。Secret Manager、Linux ODBC Driver、接続プール数、Proxy と PORT の構成を移行時に検討してください。

Alembic の初期リビジョンは新規 DB 用です。既存 DB に upgrade を実行しないでください。管理者が実際の列、制約、既定値と初期リビジョンの一致を確認した後、DDL 権限を持つ別の管理用接続設定で `alembic stamp 0001` を実行します。stamp はバージョン管理テーブルを作成・更新します。アプリユーザーには DDL 権限を付与しないでください。自動実行は行いません。

新規DBには `database/schema.sql` または Alembic の初期 upgrade のどちらか一方を使用します。両方を実行しないでください。`database/seed.sql` は任意のサンプルであり、自動実行せず、使い捨ての新規DBに限って内容を確認してから実行します。繰り返すと重複します。既存DBのメタデータは `python -m scripts.inspect_schema` で読み取り専用で確認できます。接続ユーザーに定義の参照権限がない場合は DEFAULT や CHECK の本文が NULL になり、一致の確認には管理者の確認が必要です。

## Swagger UI 操作確認

サーバー起動後 `/docs` を開き、各操作の「Try it out」から Execute します。まず GET /health と GET /health/db を実行します。POST /tasks に `{"title":"Swagger verification","status":"pending"}` を入力して作成し、返された id を控えます。GET /tasks で search にそのタイトルを入力し、GET /tasks/{id} で同じ id を指定します。PUT /tasks/{id} に `{"title":"Swagger verification updated","status":"in_progress"}`、PATCH /tasks/{id}/status に `{"status":"completed"}` を送信し、それぞれの応答を確認します。最後にその id だけを DELETE /tasks/{id} で削除し、GET で404を確認します。既存のタスクIDは更新・削除しないでください。
