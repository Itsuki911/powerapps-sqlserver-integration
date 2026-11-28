from datetime import datetime
from sqlalchemy import CheckConstraint, Integer, Unicode, UnicodeText, text
from sqlalchemy.dialects.mssql import DATETIME2
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base

class Task(Base):
    __tablename__ = 'Tasks'
    __table_args__ = (CheckConstraint("status IN ('pending', 'in_progress', 'completed')", name='CK_Tasks_Status'), {'schema': 'dbo'})
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(Unicode(200), nullable=False)
    description: Mapped[str | None] = mapped_column(UnicodeText)
    status: Mapped[str] = mapped_column(Unicode(20), nullable=False, server_default=text("'pending'"))
    created_at: Mapped[datetime] = mapped_column(DATETIME2, nullable=False, server_default=text('SYSUTCDATETIME()'))
    updated_at: Mapped[datetime] = mapped_column(DATETIME2, nullable=False, server_default=text('SYSUTCDATETIME()'))
