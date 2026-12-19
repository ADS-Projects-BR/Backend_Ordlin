import uuid
from enum import Enum

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    false,
    func,
)
from sqlalchemy import Enum as EnumSQL
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


# ==========================================
# ENUMS
# ==========================================


class LibraryStatus(str, Enum):
    reading = 'reading'
    want_to_read = 'want_to_read'
    read = 'read'
    abandoned = 'abandoned'


# ==========================================
# USUARIOS
# ==========================================


class User(Base):
    __tablename__ = 'users'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(40), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    bio = Column(Text, nullable=True)
    display_name = Column(String(80), nullable=True)
    profile_picture = Column(String(255), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    password_resets = relationship('PasswordReset', back_populates='user')
    library = relationship('UserLibrary', back_populates='user')
    favorites = relationship('FavoriteWork', back_populates='user')
    featured_works = relationship('FeaturedWork', back_populates='user')
    reviews = relationship('Review', back_populates='user')
    reading_lists = relationship('ReadingList', back_populates='user')


class PasswordReset(Base):
    __tablename__ = 'password_resets'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey('users.id', ondelete='CASCADE'),
        nullable=False,
    )
    token_hash = Column(String(255), nullable=False, unique=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship('User', back_populates='password_resets')


# ==========================================
# BIBLIOTECA DO USUARIO
# ==========================================


class UserLibrary(Base):
    __tablename__ = 'user_libraries'

    __table_args__ = (
        UniqueConstraint(
            'user_id', 'work_id', name='uq_user_work_library'
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey('users.id', ondelete='CASCADE'),
        nullable=False,
    )
    work_id = Column(
        UUID(as_uuid=True),
        ForeignKey('works.id', ondelete='CASCADE'),
        nullable=False,
    )
    status = Column(
        EnumSQL(LibraryStatus, name='library_status'),
        nullable=False,
    )
    added_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    user = relationship('User', back_populates='library')
    work = relationship('Work', back_populates='library_entries')


# ==========================================
# FAVORITOS
# ==========================================


class FavoriteWork(Base):
    __tablename__ = 'favorite_works'

    __table_args__ = (
        UniqueConstraint(
            'user_id', 'work_id', name='uq_user_work_favorite'
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey('users.id', ondelete='CASCADE'),
        nullable=False,
    )
    work_id = Column(
        UUID(as_uuid=True),
        ForeignKey('works.id', ondelete='CASCADE'),
        nullable=False,
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship('User', back_populates='favorites')
    work = relationship('Work', back_populates='favorited_by')


# ==========================================
# OBRAS EM DESTAQUE
# ==========================================


class FeaturedWork(Base):
    __tablename__ = 'featured_works'

    __table_args__ = (
        UniqueConstraint(
            'user_id', 'position', name='uq_user_position_featured'
        ),
        UniqueConstraint(
            'user_id', 'work_id', name='uq_user_work_featured'
        ),
        CheckConstraint('position >= 1', name='ck_featured_position'),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey('users.id', ondelete='CASCADE'),
        nullable=False,
    )
    work_id = Column(
        UUID(as_uuid=True),
        ForeignKey('works.id', ondelete='CASCADE'),
        nullable=False,
    )
    position = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship('User', back_populates='featured_works')
    work = relationship('Work', back_populates='featured_by')


# ==========================================
# GENEROS DAS OBRAS
# ==========================================


class WorkGenre(str, Enum):
    romance = 'Romance'
    action = 'Action'
    fantasy = 'Fantasy'
    drama = 'Drama'
    mystery = 'Mystery'
    adventure = 'Adventure'
    horror = 'Horror'
    science_fiction = 'Science fiction'


# ==========================================
# OBRAS
# ==========================================


class Work(Base):
    __tablename__ = 'works'

    __table_args__ = (
        CheckConstraint(
            "work_type IN ('manga', 'manhwa', 'manhua', 'book')",
            name='ck_work_type',
        ),
        CheckConstraint(
            "publication_status IN ('In progress', 'Completed', 'On hiatus')",
            name='ck_work_publication_status',
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(200), nullable=False)
    alternate_title = Column(String(200), nullable=True)
    work_type = Column(String(20), nullable=False)
    synopsis = Column(Text, nullable=True)
    author = Column(String(150), nullable=False)
    artist = Column(String(150), nullable=True)
    publication_status = Column(String(20), nullable=False)
    total_units = Column(Integer, nullable=True)
    unit_type = Column(String(20), nullable=True)
    cover_url = Column(Text, nullable=True)
    total_reviews = Column(Integer, nullable=False, server_default='0')
    average_rating = Column(Float, nullable=True)
    genres = Column(EnumSQL(WorkGenre, name='work_genre'), nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    library_entries = relationship('UserLibrary', back_populates='work')
    favorited_by = relationship('FavoriteWork', back_populates='work')
    featured_by = relationship('FeaturedWork', back_populates='work')
    reviews = relationship('Review', back_populates='work')
    list_items = relationship('ReadingListItem', back_populates='work')


# ==========================================
# GENEROS
# ==========================================


class Genre(Base):
    __tablename__ = 'genres'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(60), nullable=False, unique=True)
    slug = Column(String(70), nullable=False, unique=True)


class WorkGenreAssociation(Base):
    __tablename__ = 'work_genres'

    work_id = Column(
        UUID(as_uuid=True),
        ForeignKey('works.id', ondelete='CASCADE'),
        primary_key=True,
    )
    genre_id = Column(
        UUID(as_uuid=True),
        ForeignKey('genres.id', ondelete='CASCADE'),
        primary_key=True,
    )


# ==========================================
# AVALIACOES
# ==========================================


class Review(Base):
    __tablename__ = 'reviews'

    __table_args__ = (
        CheckConstraint(
            'rating BETWEEN 1 AND 5',
            name='ck_reviews_rating',
        ),
        UniqueConstraint(
            'user_id',
            'work_id',
            name='uq_user_work_review',
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey('users.id', ondelete='CASCADE'),
        nullable=False,
    )
    work_id = Column(
        UUID(as_uuid=True),
        ForeignKey('works.id', ondelete='CASCADE'),
        nullable=False,
    )

    username = Column(String(40), nullable=False)
    rating = Column(SmallInteger, nullable=False)
    comment = Column(String(500), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    user = relationship('User', back_populates='reviews')
    work = relationship('Work', back_populates='reviews')


# ==========================================
# LISTAS PERSONALIZADAS
# ==========================================


class ReadingList(Base):
    __tablename__ = 'reading_lists'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey('users.id', ondelete='CASCADE'),
        nullable=False,
    )

    name = Column(String(60), nullable=False)
    description = Column(String(300), nullable=True)
    cover_url = Column(Text, nullable=True)

    is_public = Column(
        Boolean,
        nullable=False,
        default=False,
        server_default=false(),
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    user = relationship('User', back_populates='reading_lists')
    items = relationship(
        'ReadingListItem',
        back_populates='reading_list',
        cascade='all, delete-orphan',
        passive_deletes=True,
    )


# ==========================================
# ITENS DAS LISTAS
# ==========================================


class ReadingListItem(Base):
    __tablename__ = 'reading_list_items'

    __table_args__ = (
        UniqueConstraint(
            'reading_list_id', 'work_id', name='uq_reading_list_work'
        ),
        CheckConstraint(
            'position >= 1', name='ck_reading_list_items_position'
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    reading_list_id = Column(
        UUID(as_uuid=True),
        ForeignKey('reading_lists.id', ondelete='CASCADE'),
        nullable=False,
    )
    work_id = Column(
        UUID(as_uuid=True),
        ForeignKey('works.id', ondelete='CASCADE'),
        nullable=False,
    )

    position = Column(Integer, nullable=False)

    added_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    reading_list = relationship('ReadingList', back_populates='items')
    work = relationship('Work', back_populates='list_items')
