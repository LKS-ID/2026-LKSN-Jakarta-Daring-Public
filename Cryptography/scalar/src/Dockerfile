FROM python:3.11-alpine
RUN apk add socat

WORKDIR /home/nobody
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY chall.py flag.txt .

USER nobody
EXPOSE 9999
CMD socat TCP-LISTEN:9999,reuseaddr,fork EXEC:"python3 -u chall.py"