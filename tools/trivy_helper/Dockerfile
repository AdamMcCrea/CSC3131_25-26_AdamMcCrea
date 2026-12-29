# Dockerfile for helper for trivy, allows trivy to scan all images when run

# Use base trivy image
FROM aquasec/trivy:latest

# Add bash so multiple commands can be run
RUN apk add --no-cache bash

# Copying scan all script, editing permissions and setting as entrypoint
COPY scan-all.sh /usr/local/bin/scan-all.sh
RUN chmod +x /usr/local/bin/scan-all.sh
ENTRYPOINT ["bash", "/usr/local/bin/scan-all.sh"]


