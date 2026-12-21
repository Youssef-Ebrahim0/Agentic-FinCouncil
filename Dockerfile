FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app
# Copy packaging files and application source layers
COPY pyproject.toml README.md main.py ./
COPY core/ ./core/
COPY agents/ ./agents/
COPY infra/ ./infra/
COPY data/ ./data/
# Install FinCouncil and its dependencies inside the container
RUN pip install --no-cache-dir --upgrade pip && \
pip install --no-cache-dir .
# Run the demo entrypoint by default
ENTRYPOINT ["python", "main.py"]
CMD ["--case", "0"]