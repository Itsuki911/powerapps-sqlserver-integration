"""Read-only inspection of dbo.Tasks; requires metadata visibility."""
from sqlalchemy import text
from app.database import engine

queries = {
    'columns': """SELECT c.name, t.name AS type_name, c.max_length, c.precision, c.scale,
        c.is_nullable, c.is_identity, c.default_object_id, dc.definition AS default_definition,
        CONVERT(bigint, ic.seed_value) AS seed_value, CONVERT(bigint, ic.increment_value) AS increment_value
        FROM sys.columns c JOIN sys.types t ON c.user_type_id=t.user_type_id
        LEFT JOIN sys.default_constraints dc ON c.default_object_id=dc.object_id
        LEFT JOIN sys.identity_columns ic ON c.object_id=ic.object_id AND c.column_id=ic.column_id
        WHERE c.object_id=OBJECT_ID(N'dbo.Tasks') ORDER BY c.column_id""",
    'primary_key': """SELECT kc.name, c.name AS column_name FROM sys.key_constraints kc
        JOIN sys.index_columns i ON i.object_id=kc.parent_object_id AND i.index_id=kc.unique_index_id
        JOIN sys.columns c ON c.object_id=i.object_id AND c.column_id=i.column_id
        WHERE kc.parent_object_id=OBJECT_ID(N'dbo.Tasks') AND kc.type='PK' ORDER BY i.key_ordinal""",
    'checks': """SELECT name, definition, is_disabled, is_not_trusted FROM sys.check_constraints
        WHERE parent_object_id=OBJECT_ID(N'dbo.Tasks')""",
}

with engine.connect() as connection:
    for name, query in queries.items():
        rows = connection.execute(text(query)).mappings().all()
        print(name, [dict(row) for row in rows])
