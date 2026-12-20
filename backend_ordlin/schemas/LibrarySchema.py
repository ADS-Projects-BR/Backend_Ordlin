from datetime import datetime
from uuid import UUID

from backend_ordlin.schemas.WorkSchemas import WorkResponse
from pydantic import BaseModel, ConfigDict

from .models import LibraryStatus


class LibraryCreate(BaseModel):
    work_id: UUID
    status: LibraryStatus


class LibraryUpdate(BaseModel):
    status: LibraryStatus | None = None


class LibraryPublic(BaseModel):
    user_id: UUID
    work_id: UUID
    status: LibraryStatus
    added_at: datetime
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class LibraryWithWork(LibraryPublic):
    work: WorkResponse
