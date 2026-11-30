from datetime import date, timedelta
from typing import List

from sqlalchemy import BigInteger, Column, Date, Integer, String, Text, create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from .models import StandupUpdate

Base = declarative_base()


class Entry(Base):
    __tablename__ = "standup_entries"

    id = Column(Integer, primary_key=True)
    chat_id = Column(BigInteger, nullable=False, index=True)
    user = Column(String(100), nullable=False)
    day = Column(Date, nullable=False, index=True)
    yesterday = Column(Text, nullable=False)
    today = Column(Text, nullable=False)
    blockers = Column(Text)


class StandupStore:
    def __init__(self, url: str):
        self.engine = create_engine(url)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    def save(self, update: StandupUpdate) -> None:
        """Stores an update, replacing the same person's earlier one for that day."""
        session = self.Session()
        try:
            session.query(Entry).filter_by(chat_id=update.chat_id, user=update.user, day=update.day).delete()
            session.add(Entry(**update.dict()))
            session.commit()
        finally:
            session.close()

    def for_day(self, chat_id: int, day: date) -> List[StandupUpdate]:
        session = self.Session()
        try:
            entries = (
                session.query(Entry)
                .filter(Entry.chat_id == chat_id, Entry.day == day)
                .order_by(Entry.id)
                .all()
            )
            return [StandupUpdate.from_orm(entry) for entry in entries]
        finally:
            session.close()

    def count(self, chat_id: int) -> int:
        result = self.engine.execute(
            text("SELECT COUNT(*) FROM standup_entries WHERE chat_id = :chat_id"), {"chat_id": chat_id}
        )
        return result.scalar()

    def purge_older_than(self, days: int, today: date) -> int:
        cutoff = today - timedelta(days=days)
        result = self.engine.execute(
            text("DELETE FROM standup_entries WHERE day < :cutoff"), {"cutoff": cutoff.isoformat()}
        )
        return result.rowcount
