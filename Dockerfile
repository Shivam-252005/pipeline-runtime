FROM python:3.12.7-slim-bookworm

# The platform may build from either:
# - the project repo root (pyproject.toml at /app/pyproject.toml), or
# - a parent repo that contains this project as a subfolder (pipeline-runtime/pyproject.toml).
WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    ca-certificates \
  && rm -rf /var/lib/apt/lists/*

COPY . .

RUN pip install --no-cache-dir hatchling==1.26.3 build==1.2.2 pytest==8.3.4 PyYAML==6.0.2
RUN set -eu; \
    if [ -f pyproject.toml ]; then \
      python -m build --wheel --no-isolation; \
      pip install --no-cache-dir dist/*.whl --no-deps; \
    elif [ -f pipeline-runtime/pyproject.toml ]; then \
      cd pipeline-runtime; \
      python -m build --wheel --no-isolation; \
      pip install --no-cache-dir dist/*.whl --no-deps; \
    else \
      echo "error: could not find pyproject.toml (expected repo root or pipeline-runtime/ subdir)" 1>&2; \
      ls -la; \
      exit 1; \
    fi

RUN mkdir -p /logs/verifier

ENTRYPOINT []
