# CI/CD Pipeline

This repository Supports continuous integration, delivery, and deployment, via GitHub Actions (to centralise work on the repository)

### Continuous Integration

![CI.png](../static/media/documentation_images/CI.png)

Continuous Integration is handled by the ci.yml file ([here](workflows/ci.yml))

This workflow is triggered when code is pushed into the main branch, this is so that code can be pushed into feature 
branches without having to format and add unit tests for the code, but only correct, secure, and high-quality code is 
included in the main branch.

When code is pushed to the main branch, this workflow builds a replica of the app, and tests it with various 
linting tools (using pre commit hooks), and unit tests. If any tests fail, the code is still pushed to main, but is 
not deployed, and this workflow is failed. The operation of the workflow is as follows:

- Sets up python on a linux runner
- Installs the dependencies used by the application
- Sets up node.js to install HTML linters
- HTML linters are installed using node.js
- Pre-commit hooks are run to: test code format, correctness, and vulnerabilities
- Unit tests found in the 'tests' directory are run to ensure backend code works as expected

This workflow does not use manual approval to allow for code review, since it would reduce integration speed, instead 
this should be handled via pull requests.

The following tools are used during the pre commit hooks (see [here](../.pre-commit-config.yaml):

|   Tool   |                Purpose                 |                                                       Rationale                                                        |
|:--------:|:--------------------------------------:|:----------------------------------------------------------------------------------------------------------------------:|
|  Black   | Automatically formats python into PEP8 | Automatically ensures consistently high code standards throughout the backend code, with no interference with the code |
|  Flake8  |       Python linting for flake8        |                                      Another check to ensure high code standards                                       |
|   Mypy   |          Python type checking          |                             Ensures the functions of the application communicate correctly                             |
| Prettier | Automatically formats HTML, CSS and JS |   Automatically ensures consistently high code standards throughout the frontend, with no interference with the code   |
| HTMLHint |         Linting for HTML files         |                                      Another check to ensure high code standards                                       |
|  Bandit  |   Scans for security vulnerabilities   |                   Vulnerabilities in the static code can be detected and handled prior to deployment                   |

*Bandit is configured to detect only medium and high severity/confidence vulnerabilities, since handling low severity/confidence
vulnerabilities would be very difficult, and provide little additional security*

*Each tool is also configured to only consider relevant files, i.e. excluding testing files and venv*

Each tool in the pre-commit hook can be run individually using:

        black .
        flake8 .
        mypy .
        npx prettier --check "./templates"
        npx htmlhint

*Please Note: npx requires node.js, available [here](https://nodejs.org/en)*

This workflow can be run locally using:

        act push

*Please Note: this requires docker engine to be running*

This section could be extended, mainly by implementing further tools and automatic checks for code quality and security,
and by implementing unit tests for the frontend code, which are unfortunately missing, or implementing further unit tests 
for further additions to the backend.

#### Configuration of Tools

|   Tool   |                                       Configuration                                        |                                                                    Rationale                                                                    |        Config File        |
|:--------:|:------------------------------------------------------------------------------------------:|:-----------------------------------------------------------------------------------------------------------------------------------------------:|:-------------------------:|
|  Black   |            Black is configured to ignore .venv and tests, and run in quiet mode            |                                           these directories do not need to include high quality code                                            | [here](../pyproject.toml) |
|  Flake8  |                   Flake8 ignores tests and uses a max line length of 120                   |                                tests do not need to include high quality code, and 120 lines is the max in PEP8                                 | [here](../pyproject.toml) |
|   Mypy   |                Mypy ignores migrations, tests, the venv and missing imports                |                       these directories do not need to include high quality code, and mypy incorrectly flags some imports                       | [here](../pyproject.toml) |
| Prettier |               Prettier ignores whitespace sensitivity and uses single quotes               |                      Whitespace is not used for rendering, and uses same quotations throughout, making HTML more readable                       |  [here](../.prettierrc)   |
| HTMLHint |                  HTMLHint will ignore the behaviour of doctype and titles                  |                                     most HTML files build on base.html, so have the same doctype and title                                      |  [here](../.htmlhintrc)   |
|  Bandit  | excludes tests, migrations and venv, and supresses low severity/confidence vulnerabilities | the vulnerabilities in these directories do not matter as they are not deployed, and low severity/confidence vulnerabilities have little impact |  [here](../bandit.yaml)   |

### Continuous Delivery and Deployment

Continuous Delivery and Deployment is handled by the main_that-record.yml file ([here](workflows/main_that-record.yml))

This workflow is triggered when the continuous integration pipeline is completed successfully, to ensure only correct, secure, and high-quality code
is deployed

![CD.png](../static/media/documentation_images/CD.png)

This workflow consists of three jobs:

- **Build** - Sets up python, installs dependencies and venv, and uploads app artifact
- **Deploy-Staging** - Uses a local kubernetes cluster to deploy the app to a staging environment and run smoke tests
- **Deploy Production** - Deploys the app as an azure web app

This workflow also does not use manual approval, to allow more frequent deployments.

#### Continuous Delivery

Continuous Delivery is handled by the Deploy Staging job, this tests the application prior to release in a staging environment
using automated smoke tests, this ensures that the application will perform correctly when deployed

![staging.png](../static/media/documentation_images/staging.png)

This job is triggered by the success of the 'build' job, to ensure that the app can be successfully built, so that it 
performs correctly when deployed to a staging environment. This job builds a docker image of the app and uses a local
kubernetes cluster to deploy it to a staging area, where smoke tests can be run by checking the health of the application pod.
This job will fail, preventing application deployment, if the pod is unhealthy, ensuring that the application will perform as expected
when deployed for real.

The operation of this job is as follows:

- Log in to docker hub using credentials stored securely using github secrets - so that docker hub can be used
- Build a docker image of the application that is accessed later by kubernetes deployment
- Push the application image - so that it can be accessed and deployed by the kubernetes cluster
- Set up node.js - since node.js is needed to install kubectl and kind
- Install kubectl - to the kubernetes cluster can be controlled
- Install kind and create local kubernetes cluster - this provides a local staging area for the application
- Deploy to staging - deploys application to the local kubernetes cluster using these [deployment](../tools/app/staging_deployment.yaml)
and [service](../tools/app/staging_service.yaml), which use the previously pushed application image
- Run smoke tests - this checks the health of the deployed app pod, ensuring the application works as expected

| Tool |                  Purpose                  |                    Rationale                    |
|:----:|:-----------------------------------------:|:-----------------------------------------------:|
| kind | Allows local kubernetes cluster to be run | Provides local staging area for the application |

Unfortunately, this section does not function as intended, and local kubernetes clusters are not correctly set up, as kind cannot be downloaded, 
thus, this section could be extended by fixing this job, and correctly setting up a local cluster.

This section could be extended further by including the tools used for observability, security and scalability, in the 
staging environment, and running both integration tests to ensure they work and communicate as expected.

This section could then be extended further by implementing security tests for each tool using trivy.

#### Continuous Deployment

Continuous deployment is handled by the 'Deploy Production' job, this downloads the application artifact from the 'Build' job
and deploys it as an azure web app

![production.png](../static/media/documentation_images/production.png)

This job is triggered by the success of the 'deploy staging' job, to ensure that the application performs correctly when
deployed. This job downloads the artifact of the app from the 'build' job, and deploys it as an azure web app

the operation of this job is as follows:

- Download app artifact from 'build' - this built application will be deployed to azure
- Deploy to Azure Web App - This deploys the application to azure as a web app

the application is then available [here](that-record-auf7bmbhgedwh2fm.ukwest-01.azurewebsites.net)

(Please see the 'web-app' ARM template [here](../ARM/web-app/template.json) for information about the deployment)

this section could be extended by including the tools used for observability, scalability, and security in the deployment,
this could be done by the application and each tool as azure container apps in the same environment, enabling the use of 
these tools on the deployed app.

