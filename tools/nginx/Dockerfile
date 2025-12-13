# Dockerfile for Nginx reverse proxy, copies proxy and exposes port, uses nginx.conf set up for docker environment
# network
FROM nginx:latest

COPY nginx.conf /etc/nginx/nginx.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]