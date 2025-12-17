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

|   Tool   |                Purpose                 |                                                       Rationale                                                        |
|:--------:|:--------------------------------------:|:----------------------------------------------------------------------------------------------------------------------:|
|  Black   | Automatically formats python into PEP8 | Automatically ensures consistently high code standards throughout the backend code, with no interference with the code |
|  Flake8  |       Python linting for flake8        |                                      Another check to ensure high code standards                                       |
|   Mypy   |          Python type checking          |                             Ensures the functions of the application communicate correctly                             |
| Prettier | Automatically formats HTML, CSS and JS |   Automatically ensures consistently high code standards throughout the frontend, with no interference with the code   |
| HTMLHint |         Linting for HTML files         |                                      Another check to ensure high code standards                                       |
|  Bandit  |   Scans for security vulnerabilities   |                             Vulnerabilities in the static code can be detected and handled                             |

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

The database was migrated using Flask-Migrate to build the database schema, these migrations are shown in the 'migrations' directory

Changes can be made to the databases by updating the database tables in config.py, then the databases can be migrated 
by running the following:

        flask db migrate
        flask db upgrade

To ensure the full database storage is not used, image and audio files are stored using Azure BLOB storage (see [here](ARM/storage-account/template.json)),
the database only contains string paths to each image and audio file in BLOB storage.

## Venv:

This project requires the use of a virtual environment (venv)

A venv can be created by using running the following in the terminal:

        python -m venv .venv

The venv can be activated by running the following (Windows):
        
        .venv\Scripts\Activate.ps1 

The venv can be activated by running the following (macOS / Linux):

        source .venv/bin/activate


## Observability Information:

this application uses the following tools for observability:

|   **Tool**    |                  **Purpose**                  | **Rationale** |
|:-------------:|:---------------------------------------------:|:-------------:|
| Elasticsearch |   centralised storage for application logs    |               |               
|    Kibana     |          visualisation tool for logs          |               |               
|   Filebeat    | sends log files and new log entries to Kibana |               |               
|   Logstash    |      Processes logs before visualisation      |               |               
|  Prometheus   |  Scrapes and stores metrics from application  |               |               
|    Grafana    |   visualisation tool for metrics and traces   |               |               
|     Tempo     |      Receives and sends traces from app       |               |               
|   Cadvisor    |          monitors container metrics           |               |               

These tools provide observability via: Logs, Metrics, and Traces.

#### Logs:

The following tools communicate, along with the loggers defined [here](security/logger.py), form the ELK stack:

- Elasticsearch
- Filebeat
- Logstash
- Kibana

They interact via the following flow:
![logs.png](static/media/documentation_images/logs.png)

Three loggers are defined in my application: an app log to log normal app behaviour and warnings of suspicious behaviour,
an error log to log errors that occur in the application, to allow for fast recovery, and a critical logger to log critical 
events that can prevent the application from running at all, again to allow for fast recovery. All of these loggers 
produce JSON compatible logs, so they can be more easily interpreted.

These log files, and any new additions to these files are shipped to logstash by filebeat, where they are processed and enriched, 
before being placed in centralised storage by elasticsearch (so the logs of all app instances are stored in the same place,
logs stored by elasticsearch are shipped to kibana where they can be visualised, dashboards can be created, and alerts can be set.

This flow allows logs to be gathered from all app instances, enriched so that data can be extracted more easily, and visualised so that they can be
understood and monitored more easily, and automated alerts can be set up.

This section could be expanded by interfacing logs with KEDA to allow for automatic scaling based on log entries.

#### Metrics:

The following tools communicate, along with the prometheus metrics reader sidecar application, defined [here](config.py),
to form a metrics observability stack:

- Cadvisor
- Prometheus
- Grafana

they interact via the following flow:
![metrics.png](static/media/documentation_images/metrics.png)

In this flow, prometheus scrapes metrics from the application, and cadvisor scrapes metrics from every running container, i.e.
all other tools, these application and container level metrics are exported to Prometheus where they are stored, metrics 
stored using prometheus are exported to Grafana, where they can be visualised, dashboards and automated alerts can be made,
and metrics can be monitored.

This flow allows all relevant metrics to be scraped from both the application independantly, and the container network at once.
Thus, using this we are able to monitor the metrics of both the isolated application, and the tools running alongside it, and scale or monitor accordingly.

This section could be expanded by setting up persistent dashboards and automated alerts on grafana, currently all 
dashboards and automated alerts are ephemeral, and are removed if the container network is closed.

*Prometheus has been configured to receive metrics from the application and cadvisor, allowing communication between them. See [here](tools/prometheus/prometheus.yml)*

#### Traces:

The following tools communicate, alongside the trace provider of the application, defined [here](config.py), to form a trace
observability stack:

- Tempo
- Grafana

![traces.png](static/media/documentation_images/traces.png)

In this flow, Tempo receives the traces scraped from the application trace provider and stores them in a centralised location,
traces are then exported to Grafana where they can be visualised, dashboards and automated alerts can be made, and traces can be monitored.

This flow provides a centralised storage location for traces, as well as visualising them using the same tool as was used to visualise
the metrics, allowing observers to monitor traces and metrics using the same dashboards, and simplifying the container network.

This section could, again, be expanded by setting up persistent dashboards and automated alerts on grafana, currently all 
dashboards and automated alerts are ephemeral, and are removed if the container network is closed.

*Tempo has been configured to receive traces from the application trace provider, to allow traces to be collected, 
and store traces in its own container locally, allowing traces to be exported to grafana. See [here](tools/tempo/tempo.yaml)*

## Scalability Information:
this application uses Multiple app instances and auto-scaling in Kubernetes for scalability.

When this application is run via docker compose, multiple app instances are defined and run in the same container network. Here,
Nginx acts as a reverse proxy, distributing requests across each application instance. Each application instance requires
dedicated resources from the host device, but more application instances can handle more requests in parallel, offering a 
rudimentary form of scaling.

![nginx.png](static/media/documentation_images/nginx.png)

Currently, three application instances are defined in docker compose, since this will not put any strain on a machine being used to test
the container network. If this application were deployed with Nginx to a server, more instances would be used as more resources would be available.

Nginx is used here due to its small memory usage, since using the docker engine and docker kubernetes, (which this application is designed for),
is already very resource intensive

*For docker compose, nginx is configured to use the local host as a resolver, since docker compose runs on the local host. See [here](nginx.conf)*

this is expanded upon by running this application as a kubernetes cluster. This can be done by running a local 
kubernetes cluster *(this application is designed to run with docker desktop kubernetes, 
see [here](https://docs.docker.com/desktop/use-desktop/kubernetes/))*. This application can be deployed to a kubernetes cluster
by using the following command:

        bash tools/apply_all.sh

this runs a simple shell script which deploys the application, KEDA, and all of the tools to the kubernetes cluster.

*Deployments for each tool can be found in the 'tools' directory*

When using a kubernetes cluster, the app can be reached [here](http://localhost:30080/) via nginx.

Nginx is also set up here to direct traffic to multiple app instances, defined [here](tools/app/deployment.yaml). However,
nginx resolves using the IP address of the kubernetes cluster, to enable it to work in the cluster, see [here](tools/app/deployment.yaml).

Using Kubernetes enables additional automatic scaling, via the use of minimum and maximum replicas (instances), and KEDA:

- Deployments in kubernetes can have their minimum and maximum number of replicas set, so too many or too few resources are not used.
- KEDA enables automatic scaling via HPA (which configures the application to use a set percentage of resources which can be changed during runtime),
and events based scaling, which uses metrics from prometheus to scale the application based on the application's own metrics,
see [here](tools/app/keda-app.yaml)

HPA auto-scaling can be checked by running:

        kubectl get hpa -n observability

and KEDA events based scaling can be checked by running:

        kubectl get scaledobject -n observability

Using KEDA enables automatic scaling based on events and resource usage, scaling the application on the fly, far faster and more
accurately than a human could.

This section could be expanded by deploying these kubernetes deployments 

## Maintainability Information:

Version control for this application is handled by GitHub via Git, since it also includes a number of features to aid in 
the maintenance of the application.

A commit message template is included [here](.gitmessage) in the repository to enable consistent commit messages, please run the following to configure it:

        git config commit.template .gitmessage

Commits to Git should now be performed using the git CLI, taking the form:

        git add .
        git commit
        git push

This application was designed to support the use of feature branches: this means that new features should be added 
using completely new branches, upon the completion of a feature, these branches should be reviewed by another programmer, 
before being merged with the main branch.

Each branch can be reviewed by a peers using GitHub's pull requests, this enables programmers to verify the code of other programmers
prior to pushing it to main. This, along with the code formatting checks in the CI workflow, enforces high quality, functional code.

As a result, new features should be deployed using the following pipeline:

![maintain.png](static/media/documentation_images/maintain.png)

This pipeline ensures that new features can be deployed quickly, since the only required human intervention is via a pull request.
This pipeline also ensures that the new feature is thoroughly tested and formatted, resulting in high quality code in a consistent style.

This application relies on certain infrastructure, the app is deployed using an azure web app, and image and audio files
are stored using azure BLOB storage. Information regarding the infrastructure used by this application is available via the ARM templates for 
the deployed web app ([here](ARM/web-app/template.json), and storage account ([here](ARM/storage-account/template.json))

these templates can be processed using json processing tools, e.g. jq (see [here](https://jqlang.org/manual/))

These templates were included manually, and should be updated regularly via the ARM template generator in the azure portal

This section could be expanded by updating the ARM templates automatically using the CD pipeline, or by using the ARM templates to 
define the infrastructure of this application every time this code is deployed.

This application can be built upon by adding new features using feature branches.

## Security Information:

This application uses various secure programming techniques to prevent certain web based attacks:

- **Custom Error Messages** - prevents sensitive data being leaked by default error messages (see error handler [here](config.py))
- **Password Policy** - Ensures all passwords are secure, so user accounts are secure (see strong_password() [here](accounts/views.py))
- **Parameterised Queries** - prevents SQL injection by limiting access to real queries (see songs() [here](songs/views.py)))
- **Content Security Policy** - prevents code injection attacks by defining what can run (see talisman [here](config.py))
- **Validated Inputs** - prevents code being injected into application (see validate_inputs() [here](config.py)))
- **Using HTTPS via Azure Deployment** - Data is encrypted using TLS
- **Rate Limiter** - prevents brute force attacks by limiting the n.o. requests that can be made in a particular time (see limiter [here](config.py))
- **Password Encryption** - Prevents malicious access to user accounts if database is accessed (see User() [here](config.py))

#### Secret Values:

This application stores secret values using 3 techniques depending on how the application is run:

- A Hashicorp vault is used as a secure, centralised storage for secret values when the app is run using a docker compose
- Github Secrets is used to define secret values during the CI/CD pipeline
- A .env file is used to store secrets when the application is run locally or when using kubernetes


When the application is run using a docker compose, the hashicorp vault runs alongside the containers in the container network,
the application can communicate with this vault via the use of a hvac client, defined [here](config.py), allowing the secret
values stored within the vault to be accessed.

Currently, the vault uses ths static root token 'root' for debugging purposes, this should be changed if deployed as it makes the vault very easy to access

the vault is sealed by default when a docker compose is started and must be unlocked using various API keys. For convenience,
and because the app is not deployed with a hashicorp vault, this is handled automatically using the unseal shell script (available [here](vault-config/unseal.sh)).
If actually deployed, the vault should be unsealed manually, and the API keys contained within unseal.txt should be removed from the repository
to prevent malicious access to the vault.

Since the tools used in the docker compose are not deployed, the vault is not persistent. As a result, the vault is populated
with secret values automatically when a docker compose is started using the populate shell script (available [here](vault-config/populate.sh)), 
this is for debugging purposes and should be removed if the vault is deployed, to prevent malicious access to secret values.

The vault is used here so that secret values are centralised across multiple app instances, and externalised from the repository,
so that the values of these secrets cannot be accessed by malicious parties. However, there are many elements that should be addressed before
this is used in production.

If the hashicorp vault is not running (i.e. the app is run without using the docker compose), a .env file [here](secrets.env) is used to
store and access secret values locally. This is a simple workaround for the fact that the vault is not yet deployed, and should
be removed when the vault is deployed. Unfortunately, the .env file also had to be committed to GitHub to allow the deployed
app to access secret values.

Secret values can be accessed by github workflows via github secrets, since it allows easy and secure access to secret values,
while still allowing automation using GitHub actions.

This section could be extended by deploying the hashicorp vault alongside the deployed application, removing the dependency 
on the insecure .env file.

#### Vulnerability Scanning:

SAST is performed by bandit in the CI pipeline, see [here](.github/PIPELINES.md) for more information. This identifies
insecure patterns and vulnerabilities in the source code, preventing them from reaching the deployed application.

Container scanning is performed by Trivy, this identifies vulnerabilities in each container running in the docker compose,
and produces reports of its findings, shown in the tools/trivy_helper directory.

Each container can be scanned with Trivy by running the following shell script:

        bash tools/trivy_helper/scan-all.sh

Since Trivy scans whole container images, it also performs DAST by scanning dependencies for vulnerabilities.

Trivy was used due to its fast and lightweight nature, running efficiently in an already resource-intensive container network,
(especially when kubernetes are used), and it can scan multiple different parts of the software, doubling as SAST and DAST tools.

This section could be extended by using Trivy as part of the CI/CD pipeline to automatically scan for vulnerabilities in the container 
network when the application is deployed.
























 




