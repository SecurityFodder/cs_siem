pipeline {
    agent { label 'linux' } 

    environment {
        // Global definition, can be overridden per stage if needed
        FALCON_API_URL = credentials('FALCON_API_URL')
    }

    stages {
        stage('Validation') {
            steps {
                script {
                    sh 'python ./tools/validate_rules.py'
                }
            }
        }

        stage('Build Documentation') {
            agent { 
                docker { 
                    image 'python:3.11-slim' 
                    args '-u root -v ${WORKSPACE}:/app' 
                } 
            }
            steps {
                sh '''
                    pip install mkdocs mkdocs-material pyyaml
                    python ./tools/generate_docs.py
                    mkdocs build
                '''
                // archiveArtifacts artifacts: 'site/**', fingerprint: true
            }
        }

        stage('Deploy to Pre-Production') {
            agent { 
                docker { 
                    image 'python:3.11-slim' 
                    args '-u root -v ${WORKSPACE}:/app' 
                } 
            }
            steps {
                withCredentials([
                    string(credentialsId: 'FALCON_CLIENT_ID_PREPROD', variable: 'FALCON_CLIENT_ID'),
                    string(credentialsId: 'FALCON_CLIENT_SECRET_PREPROD', variable: 'FALCON_CLIENT_SECRET')
                ]) {
                    sh '''
                        pip install ansible
                        cd /app/ansible
                        # Environment variables are passed automatically to the shell
                        ansible-playbook playbook.yml
                    '''
                }
            }
        }

        stage('Deploy to Production') {
            agent { 
                docker { 
                    image 'python:3.11-slim' 
                    args '-u root -v ${WORKSPACE}:/app' 
                } 
            }
            steps {
                // Optional: Input step for approval
                // input 'Deploy to Production?'
                
                withCredentials([
                    string(credentialsId: 'FALCON_CLIENT_ID_PROD', variable: 'FALCON_CLIENT_ID'),
                    string(credentialsId: 'FALCON_CLIENT_SECRET_PROD', variable: 'FALCON_CLIENT_SECRET')
                ]) {
                    sh '''
                        pip install ansible
                        cd /app/ansible
                        ansible-playbook playbook.yml
                    '''
                }
            }
        }   
    }
    
    post {
        always {
            cleanWs()
        }
    }
}
