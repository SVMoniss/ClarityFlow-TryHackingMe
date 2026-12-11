FROM node:24-bookworm-slim AS web
WORKDIR /build/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --include=dev --no-audit --no-fund
COPY frontend/ ./
COPY tests/test_builder.mjs /build/tests/test_builder.mjs
RUN node --test /build/tests/test_builder.mjs && npm run lint && npm run build

FROM python:3.13-slim-bookworm
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 CLARITYFLOW_BIND=0.0.0.0
COPY --from=web /build/frontend/dist ./frontend/dist
COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY backend/app/main.py backend/app/contracts.py ./backend/app/
COPY tests/test_gateway.py ./tests/test_gateway.py
RUN pip install --no-cache-dir --target /tmp/test-deps httpx==0.28.1 && PYTHONPATH=/tmp/test-deps python -m unittest discover -s tests -p test_gateway.py && rm -rf /tmp/test-deps
USER 10001:10001
EXPOSE 8765
CMD ["python", "backend/app/main.py"]
