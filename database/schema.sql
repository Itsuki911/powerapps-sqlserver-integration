-- New, empty database only. Never run against the existing dbo.Tasks table.
CREATE TABLE dbo.Tasks (
    id INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    title NVARCHAR(200) NOT NULL,
    description NVARCHAR(MAX) NULL,
    status NVARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    updated_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    CONSTRAINT CK_Tasks_Status CHECK (status IN ('pending', 'in_progress', 'completed'))
);
