FROM python:3.15-alpine

ENV SKIP_CYTHON=1
RUN pip install --no-cache-dir zeroconf==0.154.0

WORKDIR /app
COPY advertiser.py /app/advertiser.py

CMD ["python3", "-u", "/app/advertiser.py"]
