import os
from urllib.parse import urlparse


import os
from dotenv import find_dotenv, load_dotenv

_dotenv_path = find_dotenv(usecwd=True)
if _dotenv_path and os.access(_dotenv_path, os.R_OK):
    load_dotenv(_dotenv_path, override=False)


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    _database_url = os.getenv("DATABASE_URL", "").strip()
    if _database_url:
        if _database_url.startswith("mysql://"):
            _database_url = _database_url.replace("mysql://", "mysql+pymysql://", 1)
        SQLALCHEMY_DATABASE_URI = _database_url
    else:
        _mysql_user = os.getenv("MYSQL_USER", "root")
        _mysql_password = os.getenv("MYSQL_PASSWORD", "")
        _mysql_host = os.getenv("MYSQL_HOST", "localhost")
        _mysql_port = int(os.getenv("MYSQL_PORT", 3306))
        _mysql_db = os.getenv("MYSQL_DATABASE", "flaskapp")
        SQLALCHEMY_DATABASE_URI = (
            f"mysql+pymysql://{_mysql_user}:{_mysql_password}@"
            f"{_mysql_host}:{_mysql_port}/{_mysql_db}"
        )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    CLOUDINARY_URL = os.getenv("CLOUDINARY_URL", "").strip()
    CLOUDINARY_CLOUD_NAME = os.getenv("CLOUDINARY_CLOUD_NAME", "").strip()
    CLOUDINARY_API_KEY = os.getenv("CLOUDINARY_API_KEY", "").strip()
    CLOUDINARY_API_SECRET = os.getenv("CLOUDINARY_API_SECRET", "").strip()
    CLOUDINARY_UPLOAD_FOLDER = os.getenv(
        "CLOUDINARY_UPLOAD_FOLDER", "RentStyle/prendas"
    ).strip()

    if CLOUDINARY_URL and not (
        CLOUDINARY_CLOUD_NAME and CLOUDINARY_API_KEY and CLOUDINARY_API_SECRET
    ):
        parsed = urlparse(CLOUDINARY_URL)
        if parsed.scheme == "cloudinary":
            CLOUDINARY_API_KEY = CLOUDINARY_API_KEY or parsed.username
            CLOUDINARY_API_SECRET = CLOUDINARY_API_SECRET or parsed.password
            CLOUDINARY_CLOUD_NAME = CLOUDINARY_CLOUD_NAME or parsed.hostname
