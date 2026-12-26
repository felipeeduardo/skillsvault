FROM python:3.13-slim
WORKDIR /srv
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/uv
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev
COPY . .
ENV PATH="/srv/.venv/bin:$PATH"
USER 1000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0"]
