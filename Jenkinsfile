pipeline {
  agent any

  // Les IPs et noms sont centralisés ici
  environment {
    HARBOR_URL      = "192.168.56.101"      // IP réelle de ta VM Harbor
    HARBOR_PROJECT  = "fraud-classification"
    IMAGE_NAME      = "${HARBOR_URL}/${HARBOR_PROJECT}/fraud-api"
    IMAGE_TAG       = "${BUILD_NUMBER}"    // ex: 42 — unique par build
    DEPLOY_SERVER   = "192.168.45.30"      // IP réelle de ta VM prod
    DEPLOY_USER     = "deploy"
    PYTHON_MIN_RECALL = "0.80"             // gate de qualité modèle
  }

  stages {
    stage('Clone') {
      steps {
        git 'https://github.com/user/fastapi-app.git'
      }
    }
  
    stage('Train & Evaluate') {
      steps {
        sh '''
          python3 -m venv venv
          . venv/bin/activate
          pip install -r require.txt -q
          python train.py
        '''
      }
    }

    stage('Docker Build') {
      steps {
        sh """
          docker build \
            --build-arg BUILD_NUMBER=${BUILD_NUMBER} \
            -t ${IMAGE_NAME}:${IMAGE_TAG} \
            -t ${IMAGE_NAME}:latest \
          """
      }
    }

    stage('Push to Harbor') {
      steps {
        // withCredentials injecte HARBOR_USER et HARBOR_PASS
        // sans jamais les écrire dans le code
        withCredentials([usernamePassword(
          credentialsId: 'harbor-credentials',
          usernameVariable: 'HARBOR_USER',
          passwordVariable: 'HARBOR_PASS'
        )]) {
          sh """
            echo \$HARBOR_PASS | docker login ${HARBOR_URL} \
              -u \$HARBOR_USER --password-stdin

            docker push ${IMAGE_NAME}:${IMAGE_TAG}
            docker push ${IMAGE_NAME}:latest
          """
        }
      }
    }

    // stage('Deploy') {
    //   steps {
    //     withCredentials([sshUserPrivateKey(
    //       credentialsId: 'deploy-ssh-key',
    //       keyFileVariable: 'SSH_KEY'
    //     )]) {
    //       sh """
    //         ssh -i \$SSH_KEY \
    //             -o StrictHostKeyChecking=no \
    //             ${DEPLOY_USER}@${DEPLOY_SERVER} \
    //             'IMAGE_TAG=${IMAGE_TAG} \
    //              HARBOR_URL=${HARBOR_URL} \
    //              HARBOR_PROJECT=${HARBOR_PROJECT} \
    //              bash /opt/deploy/deploy.sh'
    //       """
    //     }
    //   }
    // }

  } // fin stages

  post {
    success {
      echo "Pipeline OK — image: ${IMAGE_NAME}:${IMAGE_TAG}"
    }
    failure {
      echo "Pipeline ECHOUE"
    }
    always {
      sh "docker image prune -f"
      sh "rm -rf venv"
    }
  }
} // fin pipeline
