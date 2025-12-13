# Dockerfile for elasticsearch, sets env variables and exposes ports
FROM docker.elastic.co/elasticsearch/elasticsearch:8.12.0

# env variables use single node and no security so they can be easily accessed, security could be enabled here and a
#TLS certificate could be defined
ENV discovery.type=single-node
ENV xpack.security.enabled=false

EXPOSE 9200

# Run Elasticsearch
CMD ["bin/elasticsearch"]