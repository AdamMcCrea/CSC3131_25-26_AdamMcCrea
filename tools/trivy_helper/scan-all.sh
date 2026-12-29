#!/bin/bash
REPORT_DIR="reports"
mkdir -p "$REPORT_DIR"

# List of images to scan
IMAGES=(
  "docker.elastic.co/elasticsearch/elasticsearch:8.12.0"
  "docker.elastic.co/kibana/kibana:8.12.0"
  "docker.elastic.co/beats/filebeat:9.2.0"
  "docker.elastic.co/logstash/logstash:8.12.0"
  "prom/prometheus:latest"
  "grafana/grafana:latest"
  "grafana/tempo:latest"
  "gcr.io/cadvisor/cadvisor:latest"
  "hashicorp/vault:1.15"
  "nginx:latest"
  "adammccrea/that-record:latest"
)

# Scanning each image
for IMAGE in "${IMAGES[@]}"; do
  IMAGE_NAME=$(echo $IMAGE | tr '/:' '_')   # sanitizing name for filename
  echo "Scanning $IMAGE ..."
  # Storing report
  trivy image --severity HIGH,CRITICAL --format json -o "$REPORT_DIR/$IMAGE_NAME.json" $IMAGE
done

echo "All scans complete. Reports saved in $REPORT_DIR"




