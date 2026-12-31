# Image officielle Jenkins, version stable (LTS), Java 21, base Debian
FROM jenkins/jenkins:lts-jdk21

# droits administrateur pour installer des programmes
USER root

# Python (entraîner et tester) et curl (télécharger la clé de Docker)
RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl python3 python3-venv python3-pip \
    && rm -rf /var/lib/apt/lists/*

# Le client Docker seulement : le moteur est celui de Docker Desktop
RUN install -m 0755 -d /etc/apt/keyrings \
    && curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc \
    && . /etc/os-release \
    && echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian $VERSION_CODENAME stable" > /etc/apt/sources.list.d/docker.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends docker-ce-cli docker-buildx-plugin \
    && rm -rf /var/lib/apt/lists/*

# Les plugins Jenkins, installés dès la construction de l'image
COPY plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --plugin-file /usr/share/jenkins/ref/plugins.txt

USER jenkins
