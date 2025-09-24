# syntax=docker/dockerfile:1.7
FROM python:3.11-slim

# Install uv (https://docs.astral.sh/uv/)
RUN pip install --no-cache-dir uv

WORKDIR /app
COPY pyproject.toml uv.lock /app/
# Resolve & cache deps first (speeds rebuilds)
RUN uv sync --frozen --no-install-project

# Now copy project
COPY app/ /app/app/
COPY README.md /app/README.md

# Create data dir for caching & mount as volume at runtime
RUN mkdir -p /data
VOLUME ["/data"]

EXPOSE 8501
ENV STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
ENV PYTHONUNBUFFERED=1

# Run streamlit through uv's venv
CMD ["uv", "run", "streamlit", "run", "app/streamlit_app.py", "--server.address=0.0.0.0", "--server.port=8501"]