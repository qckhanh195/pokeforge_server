
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS

# Database ORM
db = SQLAlchemy()

# Database migration
migrate = Migrate()

# Cross-Origin Resource Sharing
cors = CORS()
