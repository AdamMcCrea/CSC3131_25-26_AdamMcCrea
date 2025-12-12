# Dockerfile for kibana, sets env variables and exposes ports
FROM docker.elastic.co/kibana/kibana:8.12.0

ENV ELASTICSEARCH_HOSTS=http://elasticsearch:9200

EXPOSE 5601

CMD ["bin/kibana"]