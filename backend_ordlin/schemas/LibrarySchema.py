from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from backend_ordlin.core.models import LibraryStatus
from backend_ordlin.schemas.WorkSchema import WorkResponse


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
