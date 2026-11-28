-- Optional sample for a NEW disposable database only. Never run automatically.
-- Repeated execution inserts duplicates. Review before manually executing.
INSERT INTO dbo.Tasks (title, description, status)
VALUES (N'Sample task', N'Example data for a new database', N'pending');
