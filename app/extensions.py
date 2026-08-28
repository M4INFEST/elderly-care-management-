from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_bcrypt import Bcrypt
from flask_socketio import SocketIO
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address


db = SQLAlchemy()
jwt = JWTManager()
bcrypt = Bcrypt()
socketio = SocketIO(cors_allowed_origins='*')

# Phase 5.2: Rate limiter — keyed by client IP
# Swap storage_uri to "redis://localhost:6379" in production
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[],        # No global limit — applied per-route
    storage_uri="memory://"
)

