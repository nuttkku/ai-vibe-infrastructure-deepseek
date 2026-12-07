# Python runtime for tools/, mcp_server/ and app/. Source is bind-mounted at /work.
FROM python:3.12-slim
WORKDIR /work
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
CMD ["python", "tools/check.py"]
