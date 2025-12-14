# CSC3131_25-26_AdamMcCrea

## This repository contains a music streaming application programmed using python flask

This repository has been deployed via azure and is available [here](that-record-auf7bmbhgedwh2fm.ukwest-01.azurewebsites.net),
The CD pipeline is available [here](.github/workflows/main_that-record.yml)

## requirements to run:
- python 3.8+, although this project is designed to run using python 3.12
- Virtual Environment (see below)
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

|    **Tool**     |                        **Purpose**                         | **Port number** |  
|:---------------:|:----------------------------------------------------------:|:---------------:|
|  Elasticsearch  |          centralised storage for application logs          |      9200       |
|     Kibana      |                visualisation tool for logs                 |      5601       |
|    Filebeat     |                 sends log files to Kibana                  |       N/A       |
|    Logstash     |            Processes logs before visualisation             |      5044       |
|   Prometheus    |        Scrapes and stores metrics from application         |      9090       |
|     Grafana     |         visualisation tool for metrics and traces          |      3000       |
|      Tempo      |             Receives and sends traces from app             |      3200       |
|    Cadvisor     |                 monitors container metrics                 |      8080       |
|      Nginx      | reverse proxy to direct requests to multiple app instances |       80        |
|       app       | Application set up with 3 app instances to handle requests |       N/A       |
| Hashicorp Vault |               Securely stores secret values                |      8200       | 

To run the application with these tools, simply run the following in the terminal to the run tools and application in 
docker

        docker compose up -d

The application will then be available via Nginx [here](http://localhost:8080)

Other tool interfaces will be available using the following hyperlink, with the port number from the above table

        http://localhost:<port number>

The application can then be stopped by running the following in the terminal:

        docker compose down

*The use of docker requires 'docker engine' to be running, available [here](https://docs.docker.com/engine/)*

The login credentials for Grafana are shown below:

        user: admin
        pass: admin

## To run tests:

To run unit tests for the backend code, simply run thr following in the terminal:

        pytest

To adhere to PEP 8 code standards, and to ensure valid and readable code, the following code standards tools have been used:

|   Tool   |                Purpose                 |
|:--------:|:--------------------------------------:|
|  Black   | automatically formats python into PEP8 |
|  Flake8  |       python linting for flake8        |
|   Mypy   |          python type checking          |
| Prettier | Automatically formats HTML, CSS and JS |
| HTMLHint |         linting for HTML files         |
|  Bandit  |   Scans for security vunerabilities    |  

Individual tools can be run using the following respectively:

        black .
        flake8 .
        mypy .
        npx prettier --check "./templates"
        npx htmlhint

Unit tests and code standards tools have been configured to be run when the code is pushed to GitHub, these pre push tests
can be run using the following:

        act push

*This also requires docker engine*

The CI pipeline is available [here](.github/workflows/ci.yml)

## Database:

This project uses a local sqlite database to test the use of the database by the backend, and is available [here](instance/test.db)

The main database for the project is a MySQL database hosted on Aiven, with the following URI:

        mysql://avnadmin:AVNS_-epCjblUpmgvSMG_nqt@that-record-adampatchettmccrea-615a.e.aivencloud.com:16458/defaultdb?ssl-mode=REQUIRED

The certificate that enables communication with the hosted database is available [here](ca.pem)

The databases was migrated using Flask-Migrate to build the database schema, these migrations are shown in the 'migrations' directory

Changes can be made to the databases by updating the database tables in config.py, then the databases can be migrated 
by running the following:

        flask db migrate
        flask db upgrade

## Venv:

This project requires the use of a virtual environment (venv)

A venv can be created by using running the following in the terminal:

        python -m venv .venv

The venv can be activated by running the following (Windows):
        
        .venv\Scripts\Activate.ps1 

The venv can be activated by running the following (macOS / Linux):

        source .venv/bin/activate

## Logging:

Although this application stores its logs using Elasticsearch, log files for different log levels are available to view in the 'logs' directory, 
these logs are formatted using a JSON formatter, so can be processed using tools like jq, available [here](https://jqlang.org/)

These log files use rotating file handlers to prevent individual lof files becoming too large

## Where Files can be found (for developers):

### Python Backend:

The configuration for the flask application, app definition, defined classes and database tables, metrics / tracing sidecar operations, 
and defined CLI commands can be found in 'config.py' ([here](config.py)).

The app is run in 'app.py' ([here](app.py)).

The backend for the pages of the application can be found in the 'accounts', 'songs', and 'playlists' packages, 
with view functions to define the behaviour of each page and link in the 'views.py' files, and with the flask forms
used for each page in the 'forms.py' files, pages are defined using blueprints defined in views.py.

Loggers, and the functions that wrap them, can be found [here](security/logger.py)

Unit tests for the backend code can be found in the 'tests' package, which is separated into packages that mirror the 
packages used in the backend, the app configuration for tests can be found [here](tests/test_config.py)

### Frontend:
The frontend for the pages of the application can be found in the 'templates' directory, which contains the HTML files
used to render each page, JINJA2 is used to enable communication between the frontend and backend, and Javascript is embedded
directly in these HTML files. Each template builds on 'base.html' using JINJA2, so that a sidebar and media player are rendered on every page

### Tools / other:

Config files for code formatting tools, and Nginx when run locally can be found in the project root

Dockerfiles and config files for each devops tool can be found in the 'tools' directory, this enables the creation of container apps for each tool

## Licences:

Licenses and credits for the songs used are shown [here](LICENSE.md)

All songs were sourced from https://freemusicarchive.org/, and  each have CC BY 4.0 licences, so can be freely shared with credit

## Secrets:

Sensitive, secret values are defined in a .env file and stored in a hashicorp vault, to store secrets or update secret values,
simply run the following:

        flask secrets

