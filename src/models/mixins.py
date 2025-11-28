from sqlalchemy import Column, Boolean
from datetime import datetime

class SoftDeleteMixin:
    is_active = Column(Boolean, default=True, nullable=False)

    def soft_delete(self):
        self.is_active = False
