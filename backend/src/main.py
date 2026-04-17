from __future__ import annotations

import sys
from pathlib import Path

WORKSPACE_DIR = Path(__file__).resolve().parents[2]
if str(WORKSPACE_DIR) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_DIR))

from pycore.api import APIConfig, APIServer
from pycore.core import LogLevel, Logger, LoggerConfig, get_logger
from src.api.routes.auth import router as auth_router
from src.api.routes.chat import router as chat_router
from src.api.routes.dashboard import router as dashboard_router
from src.api.routes.knowledge import router as knowledge_router
from src.api.routes.review import router as review_router
from src.api.routes.ticket import router as ticket_router
from src.core.config import get_settings
from src.db.session import close_db, init_db

settings = get_settings()

Logger.configure(
    LoggerConfig(
        level=LogLevel.DEBUG if settings.debug else LogLevel.INFO,
        app_name=settings.app_name,
        json_format=False,
    )
)

logger = get_logger()

server = APIServer(
    APIConfig(
        title="智能客服系统后端",
        description="智能客服系统 MVP 后端服务",
        version="0.1.0",
        host=settings.host,
        port=settings.port,
        debug=settings.debug,
        reload=False,
        cors_origins=settings.cors_origins,
    )
)

server.on_startup(init_db)
server.on_shutdown(close_db)
server.include_router(auth_router)
server.include_router(chat_router)
server.include_router(dashboard_router)
server.include_router(knowledge_router)
server.include_router(ticket_router)
server.include_router(review_router)

app = server.app


if __name__ == "__main__":
    logger.info("Starting backend server", host=settings.host, port=settings.port)
    server.run()
