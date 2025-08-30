FROM python:alpine
WORKDIR /usr/local/app
RUN mkdir /usr/local/files && touch /usr/local/files/etf_api.log && chmod 777 /usr/local/files/etf_api.log

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY get_api_data_daily.py ./
COPY config.py ./
COPY connect.py ./

RUN addgroup -S app && adduser -S app -G app
USER app

CMD ["python3", "get_api_data_daily.py"]
