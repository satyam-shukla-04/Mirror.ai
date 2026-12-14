FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_NO_CACHE=1

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:0.13.15 /uv /usr/local/bin/uv
COPY requirements-core.txt requirements-voice.txt ./
RUN uv pip install --system -r requirements-core.txt

ARG MIRROR_VOICE_ENABLED=1
ENV MIRROR_VOICE_ENABLED=${MIRROR_VOICE_ENABLED}
RUN if [ "$MIRROR_VOICE_ENABLED" = "1" ]; then \
        apt-get update \
        && apt-get install -y --no-install-recommends ffmpeg libsndfile1 \
        && rm -rf /var/lib/apt/lists/* \
        && uv pip install --system --index https://download.pytorch.org/whl/cpu torch==2.12.1 torchaudio \
        && uv pip install --system -r requirements-voice.txt; \
    fi \
    && uv pip check --system

COPY . .

EXPOSE 10000
CMD ["python", "-m", "frontend.main"]
