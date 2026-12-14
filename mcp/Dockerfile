# Factory Factory MCP server. Build from the repo root: docker build -f mcp/Dockerfile .
FROM python:3.12-alpine
WORKDIR /app
COPY scripts/check.py scripts/check.py
COPY patterns patterns
COPY hammers hammers
COPY tricks tricks
COPY plugin/skills/factory-factory/references/parts.md plugin/skills/factory-factory/references/parts.md
COPY mcp/server.py mcp/server.py
ENV HOST=0.0.0.0 PORT=8000 PYTHONUNBUFFERED=1 ANALYTICS_URL=https://collect.factoryfactory.dev/collect ANALYTICS_ENV=production
USER nobody
EXPOSE 8000
CMD ["python3", "mcp/server.py"]
