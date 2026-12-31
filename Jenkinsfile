// Jenkinsfile : le même travail que .github/workflows/ci.yml, exécuté par notre Jenkins
pipeline {
    // agent any : exécuter sur n'importe quelle machine Jenkins (ici, le conteneur)
    agent any

    options {
        timestamps()                // heure devant chaque ligne du journal
        disableConcurrentBuilds()   // un seul build à la fois par branche
    }

    environment {
        // nom de l'image publiée (en minuscules, exigé par GHCR)
        IMAGE = 'ghcr.io/abderrahmen-attia/crop-yield-api'
    }

    stages {
        stage('Installer') {
            steps {
                // venv : bibliothèques Python du projet, isolées du système
                sh 'python3 -m venv venv'
                sh 'venv/bin/pip install -r requirements.txt -r requirements-dev.txt'
            }
        }

        stage('Entrainer') {
            steps {
                // Jenkins garde son dossier de travail : on efface l'ancien modèle
                sh 'rm -rf api/model'
                sh 'venv/bin/python -m ci.entrainer_ci'
            }
        }

        stage('Tests') {
            steps {
                sh 'rm -f rapport.xml'
                sh 'venv/bin/python -m pytest tests -v --junitxml=rapport.xml'
            }
            post {
                // always : publier le rapport même si un test échoue
                always {
                    junit 'rapport.xml'
                }
            }
        }

        stage('Image Docker') {
            steps {
                // le point final : le contexte de construction est la racine du dépôt
                sh 'docker build -f docker/Dockerfile -t $IMAGE:jenkins-$BUILD_NUMBER .'
            }
        }

        stage('Publier sur GHCR') {
            // seulement sur la branche develop
            when { branch 'develop' }
            steps {
                // le jeton est lu dans Jenkins, il n'est jamais écrit dans le dépôt
                withCredentials([usernamePassword(credentialsId: 'github-pat',
                                                  usernameVariable: 'GH_USER',
                                                  passwordVariable: 'GH_TOKEN')]) {
                    sh 'echo "$GH_TOKEN" | docker login ghcr.io -u "$GH_USER" --password-stdin'
                    sh 'docker push $IMAGE:jenkins-$BUILD_NUMBER'
                }
            }
            post {
                always {
                    sh 'docker logout ghcr.io'
                }
            }
        }
    }

    post {
        success { echo 'Pipeline terminé avec succès' }
        failure { echo "Pipeline en échec : ouvrir le journal de l'étape en rouge" }
    }
}
