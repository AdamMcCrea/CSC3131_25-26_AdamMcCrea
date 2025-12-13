# CSC3131_25-26_AdamMcCrea

## This repository contains a music streaming application programmed using python flask

This repository has been deployed via azure and is available [here](that-record-auf7bmbhgedwh2fm.ukwest-01.azurewebsites.net)

## requirements to run:
- python 3.8+, although this project is designed to run using python 3.12
- dependencies outlined in requirements.txt

### How to install dependancies:
please run the following in the terminal

        pip install -r requirements.txt

## How to run the app locally:
*This application is not designed to run individually , and is instead designed to run alongside the tools defined in docker-compose.yml*

To run this application individually on a development server, simply run the following in the terminal:

        flask run

or alternatively run the **'app.py'** script

To run this application individually on a production server, simply run the following in the terminal:

        flask prod

*If running the application individually, you may see the error:*
        
        Transient error StatusCode.UNAVAILABLE encountered while exporting traces to tempo:4317

This is due to my use of OpenTelemetry to export traces when tools are used, if tools are not used, i.e. when running locally,
this will trigger the error since OpenTelemetry has no endpoint.

You may want to seed the database before you run this application to reboot it to its initial state, where it only 
contains the songs, to do this, simply run the following in the terminal:

        flask seed

**Warning:** seeding the database will remove anything added to the database, including user accounts and playlists

## How to run this application with tools:

This application is designed to run alongside the tools detailed below:

|   **Tool**    |                        **Purpose**                         | **Port number** |  
|:-------------:|:----------------------------------------------------------:|:---------------:|
| Elasticsearch |          centralised storage for application logs          |      9200       |
|    Kibana     |                visualisation tool for logs                 |      5601       |
|   Filebeat    |                 sends log files to Kibana                  |       N/A       |
|   Logstash    |            Processes logs before visualisation             |      5044       |
|  Prometheus   |        Scrapes and stores metrics from application         |      9090       |
|    Grafana    |         visualisation tool for metrics and traces          |      3000       |
|     Tempo     |             Receives and sends traces from app             |      3200       |
|   Cadvisor    |                 monitors container metrics                 |      8080       |
|     Nginx     | reverse proxy to direct requests to multiple app instances |       80        |
|      app      | Application set up with 3 app instances to handle requests |       N/A       |

To run the application with these tools, simply run the following in the terminal

        docker compose up -d

The application will then be available via Nginx [here](http://localhost:80)


## To run tests:

To run unit tests for the backend code, simply run thr following in the terminal

        pytest

act push to run unit tests and formatting tools

Grafana login:
user: admin
pass: admin