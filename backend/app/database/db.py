# SQLAlchemy database bağlantısı için kullanılıyor
from sqlalchemy import create_engine

# ORM işlemleri için session yönetimi
from sqlalchemy.orm import sessionmaker

# PostgreSQL bağlantı adresi
DATABASE_URL = (
    "postgresql://admin:admin@db/dataplatform"
)

# Database engine oluşturuyoruz
engine = create_engine(DATABASE_URL)

# Session factory oluşturuyoruz
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)