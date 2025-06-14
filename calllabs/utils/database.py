from sqlalchemy.orm import declarative_base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
from urllib.parse import quote_plus as urlquote
import os
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

from calllabs.config.constants import DB_SETTINGS

load_dotenv(os.getcwd()+os.sep+"calllabs"+os.sep+".env",override=False)

def create_database_uri(DB_SETTINGS,current_user=False):
    database = DB_SETTINGS.get("database")
    host = DB_SETTINGS.get("host")
    port = DB_SETTINGS.get("port")
    user = DB_SETTINGS.get("user")
    password = DB_SETTINGS.get("password")
    driver = DB_SETTINGS.get("driver")
    quoted_password = urlquote(password) 
    database_uri = f"{driver}://{user}:{quoted_password}@{host}:{port}/{database}"#.replace('%', '%%')
    if current_user:
        return database_uri,user
    else:
        return database_uri
    
DATABASE_URI = os.getenv("DATABASE_URI")
DATABASE_URI = create_database_uri(DB_SETTINGS) if DATABASE_URI is None else DATABASE_URI
print("connecting to : ",DATABASE_URI)

engine = create_engine(DATABASE_URI,
                        pool_size=10,
                        max_overflow=2,
                        pool_recycle=300,
                        pool_pre_ping=True,
                        pool_use_lifo=True,
                    #     connect_args={
                    #     "keepalives": 1,
                    #     "keepalives_idle": 30,
                    #     "keepalives_interval": 10,
                    #     "keepalives_count": 5,
                    # }
                    )
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Dependency for DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


