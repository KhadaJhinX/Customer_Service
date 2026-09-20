FROM ghcr.m.daocloud.io/astral-sh/uv:python3.12-bookworm-slim
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --no-dev --index-url https://mirrors.aliyun.com/pypi/simple
COPY . .
EXPOSE 18082
CMD [".venv/bin/python", "-m", "khadajhin.main"]