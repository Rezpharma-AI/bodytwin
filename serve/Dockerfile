FROM python:3.12-slim
ARG SKLEARN_VERSION
RUN test -n "$SKLEARN_VERSION" || (echo "pass --build-arg SKLEARN_VERSION=<manifest sklearn_version>" && exit 1)
WORKDIR /app
COPY requirements-serve.txt .
RUN grep -v '^scikit-learn' requirements-serve.txt > r.txt \
 && pip install --no-cache-dir -r r.txt "scikit-learn==${SKLEARN_VERSION}"
COPY bodytwin_service.py .
RUN useradd -r -u 10001 bodytwin
USER bodytwin
ENV BODYTWIN_ARTIFACTS=/artifacts
EXPOSE 8100
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8100/health',timeout=2)"
CMD ["uvicorn", "bodytwin_service:app", "--host", "0.0.0.0", "--port", "8100"]
