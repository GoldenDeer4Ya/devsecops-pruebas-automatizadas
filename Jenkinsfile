pipeline {
    agent any

    environment {
        APP_URL = 'http://vuln-app:5000'   // nombre del contenedor en la red de Docker de Jenkins
    }

    stages {
        stage('Build') {
            steps {
                sh 'python3 -m venv venv'
                sh './venv/bin/pip install -r requirements.txt'
                sh 'docker build -t vuln-app .'
            }
        }
        stage('Test') {
            steps {
                sh './venv/bin/python -m unittest -v'
            }
        }
        stage('Analyze') {
            steps {
                // Análisis estático de calidad y seguridad con SonarQube
                withSonarQubeEnv('SonarQube') {
                    sh """${tool 'SonarScanner'}/bin/sonar-scanner \
                        -Dsonar.projectKey=devsecops-pruebas-automatizadas \
                        -Dsonar.sources=. \
                        -Dsonar.exclusions=venv/**,**/__pycache__/**,*-report.* \
                        -Dsonar.python.version=3.12"""
                }
            }
        }
        stage('Deploy') {
            steps {
                // Entorno de prueba: http://localhost:5051 desde el navegador, vuln-app:5000 para ZAP
                sh 'docker rm -f vuln-app || true'
                sh 'docker run -d --name vuln-app --network jenkins_default -p 5051:5000 vuln-app'
            }
        }
        stage('Security Test') {
            steps {
                // Análisis de dependencias con OWASP Dependency-Check
                // La base del NVD se actualiza desde los archivos anuales: la API sin clave es lenta y falla con error 524
                // Se escanean los paquetes instalados en venv/lib: requirements.txt solo trae nombre y versión, sin fabricante para cruzar con el NVD
                dependencyCheck odcInstallation: 'DependencyCheck',
                    additionalArguments: '--scan requirements.txt --scan venv/lib --out . --enableExperimental --disableOssIndex --disableAssembly --format HTML --format XML --data /var/jenkins_home/odc-data --nvdDatafeed https://nvd.nist.gov/feeds/json/cve/2.0/nvdcve-2.0-{0}.json.gz'
                dependencyCheckPublisher pattern: 'dependency-check-report.xml'

                // Análisis dinámico con OWASP ZAP (imagen oficial de Docker) contra la app desplegada
                sh """docker run --rm --network jenkins_default -u root \
                    -v jenkins_jenkins_home:/zap/wrk ghcr.io/zaproxy/zaproxy:stable \
                    zap-full-scan.py -t ${APP_URL} -m 1 -I \
                    -r workspace/${JOB_NAME}/zap-report.html -x workspace/${JOB_NAME}/zap-report.xml"""
            }
        }
    }

    post {
        always {
            publishHTML(target: [reportDir: '.', reportFiles: 'zap-report.html', reportName: 'OWASP ZAP Report',
                                 keepAll: true, alwaysLinkToLastBuild: true, allowMissing: true])
            publishHTML(target: [reportDir: '.', reportFiles: 'dependency-check-report.html', reportName: 'Dependency-Check Report',
                                 keepAll: true, alwaysLinkToLastBuild: true, allowMissing: true])
            archiveArtifacts artifacts: '*-report.*', allowEmptyArchive: true
        }
    }
}
