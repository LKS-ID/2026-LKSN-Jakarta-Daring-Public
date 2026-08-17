FROM python:3.9-slim

RUN apt-get update && \
    apt-get -y install socat && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

RUN useradd -m analyst
WORKDIR /home/analyst

COPY dfir-ws01.py /home/analyst/

RUN chown -R root:root /home/analyst && \
    chmod -R 555 /home/analyst

EXPOSE 19837

ENTRYPOINT ["socat", "TCP-LISTEN:19837,reuseaddr,fork,nodelay,su=analyst", "EXEC:'timeout 120 python3 dfir-ws01.py'"]