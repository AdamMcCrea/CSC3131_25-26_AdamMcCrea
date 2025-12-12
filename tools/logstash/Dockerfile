# Dockerfile for logstash, copies config file and exposes port
FROM docker.elastic.co/logstash/logstash:8.12.0

COPY logstash.conf /usr/share/logstash/pipeline/logstash.conf

EXPOSE 5044
