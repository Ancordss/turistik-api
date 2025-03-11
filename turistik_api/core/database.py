# database.py
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv
import oracledb

load_dotenv()

# Configure the Oracle Wallet
wallet_location = os.path.abspath("Wallet_turistik")
os.environ["TNS_ADMIN"] = wallet_location

# Oracle connection string using wallet
ORACLE_CONNECTION_STRING = os.getenv("DATABASE_URL")

# Configure the Oracle connection
engine = create_engine(
    ORACLE_CONNECTION_STRING,
    connect_args={
        "config_dir": wallet_location,
        "wallet_location": wallet_location,
        "wallet_password": None,
        "ssl_server_dn_match": True
    }
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()