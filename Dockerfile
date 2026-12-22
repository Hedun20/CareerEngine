FROM python:3.12-slim
WORKDIR /app
COPY task_queue.py telegram_control.py telegram_transport.py run_telegram.py ./
RUN useradd --uid 10001 --create-home career && mkdir /data && chown career:career /data
USER career
ENV PYTHONUNBUFFERED=1
CMD ["python","run_telegram.py","--db","/data/career.db"]
