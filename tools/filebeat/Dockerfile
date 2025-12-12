# Dockerfile for Filebeat, copies config file and runs filebeat
FROM docker.elastic.co/beats/filebeat:9.2.0

COPY filebeat.yml /usr/share/filebeat/filebeat.yml

USER root

CMD ["filebeat", "-e", "--strict.perms=false"]