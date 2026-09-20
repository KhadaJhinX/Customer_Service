import uvicorn

from khadajhin.config.config import settings
from khadajhin.utils.database import init_db_engine
from khadajhin.utils.http_client import init_http_client

# 进程
if __name__ == "__main__":
    # reload=True  # init_db_engine()没有生效
    # init_db_engine()
    # init_http_client()
    uvicorn.run(
        "khadajhin.api.app:app",
        host=settings.app_host,
        port=settings.app_port,
    )
