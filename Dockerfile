# syntax=docker/dockerfile:1
# One image for CI, the cloud demo and on-prem production (decision 0005).
# Configuration comes only from LACMS_* environment variables.

# ---- build: compile wheels for the app and its dependencies ---------------
FROM python:3.12-slim AS build
ENV PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_NO_CACHE_DIR=1
WORKDIR /src
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip wheel --wheel-dir /wheels .

# ---- runtime: small image, no compilers, non-root user ---------------------
FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    LACMS_ENV=production \
    WEB_CONCURRENCY=2
RUN groupadd --system lacms && useradd --system --gid lacms --home-dir /app lacms
WORKDIR /app
COPY --from=build /wheels /wheels
RUN pip install --no-index --find-links=/wheels lacms && rm -rf /wheels
COPY deploy/docker/entrypoint.sh /usr/local/bin/lacms-entrypoint
USER lacms
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=4)"]
ENTRYPOINT ["lacms-entrypoint"]
# Uvicorn runs $WEB_CONCURRENCY worker processes and restarts any that die.
# --forwarded-allow-ips: trust X-Forwarded-* only because the app port is
# never exposed publicly; it is reached only through the reverse proxy.
CMD ["uvicorn", "lacms.main:app", "--host", "0.0.0.0", "--port", "8000", \
     "--proxy-headers", "--forwarded-allow-ips", "*", "--no-server-header"]
