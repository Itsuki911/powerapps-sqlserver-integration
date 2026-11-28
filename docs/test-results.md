# 検証結果

2026-11-28: Python 3.11.15 の仮想環境で `python -m pytest -v` は 3 passed、0 failed、1 skipped。Starlette と AnyIO 間に非推奨警告が1件あります。DB ヘルスの成功ケースはモックです。OpenAPI と docs の HTTP 応答を確認しました。

接続確認スクリプトは失敗しました。DB_PASSWORD が未設定であり、ODBC Driver 18 も検出できていません。実環境の SQL Server 接続、スキーマ一致、CRUD 統合テスト、ブラウザーからの Swagger UI 操作は未検証です。開発者がパスワードとドライバーを確認し、実環境で再検証する必要があります。既存データに対する破壊的な操作は実行していません。Python 3.12 での検証も未実施です。

追記: 統合テストを有効にして再実行した結果、1件失敗。DBヘルスが503を返したため作成・削除処理には到達していません。pyodbc から ODBC Driver 18 を確認でき、localhost:1433 は到達可能です。制限外の接続診断では SQLSTATE 28000、SQL Server エラー 18456（ログイン失敗）でした。前記のドライバー未検出は訂正します。`.env` にはパスワードが設定されていますが、その正否は確認できません。

再実行: `RUN_DB_INTEGRATION=1` で実SQL Server統合テストが1件成功、0件失敗。DBヘルス、作成、詳細取得、検索、更新、ステータス変更、絞り込み、テスト行の削除を確認しました。SQLAlchemyがSQL Serverバージョン `17.0.1000.7` を認識できない警告と、Starlette/AnyIOの非推奨警告が出ています。Python 3.12、ブラウザーでのSwagger操作、スキーマの厳密な一致は引き続き未検証です。

## 最終確認

- Python 3.11.15、SQLAlchemy 2.0.49、FastAPI 0.115.12、Starlette 0.46.2、AnyIO 4.14.1、pyodbc 5.2.0。依存関係は `pip check` で整合。
- `RUN_DB_INTEGRATION=1`、`python -m pytest -v -p no:cacheprovider`：4件成功、0件失敗、0件スキップ、警告なし。SQL Serverの実CRUDとモックを含む。テストは作成した行を削除した。
- SQLAlchemy 2.0.41 は古いバージョン番号の上限判定で17を警告していた。[公式変更履歴](https://docs.sqlalchemy.org/en/20/changelog/changelog_20.html)と[Issue #13185](https://github.com/sqlalchemy/sqlalchemy/issues/13185)によると、この警告は旧FreeTDSの問題に由来し、2.0.49で上限判定を削除した。警告の解消は全機能の互換性保証を意味しない。今回の実CRUDで使用した範囲は成功した。
- AnyIO 4.15以降で `anyio.abc.BlockingPortal` が非推奨となり、StarletteのTestClientの型参照がimport時に警告する。実行時の直ちの失敗ではないが、警告をエラー扱いする環境ではテスト収集に影響する。[Issue #3497](https://github.com/Kludex/starlette/issues/3497)。Starlette 1.7.0で修正されたが現行FastAPIの許容範囲外のため、今回はAnyIO 4.14.1に固定した。将来FastAPIとStarletteを一緒に更新し固定を見直す。警告は抑制していない。
- SQL Serverの読み取り専用メタデータで、6列の名称、int、nvarchar(200)、nvarchar(max)、nvarchar(20)、datetime2(7)、NULL可否、idのPKとIDENTITY(1,1)がモデル・schema.sql・初期マイグレーションに一致。status、created_at、updated_atにDEFAULT制約が存在し、CK_Tasks_Statusは有効かつ信頼済み。ただしアプリユーザーからDEFAULTとCHECKの本文は見えず、式の一致は未検証。管理者が本文を確認してからstampすること。
- Swagger UIのHTMLとOpenAPIの応答は自動テストで確認済み。ブラウザー上の各API操作は未実施。手順は local-setup.md に記載。既存データは変更・削除していない。schema.sql、seed.sql、Alembicは既存DBに適用していない。
