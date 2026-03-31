FROM dorowu/ubuntu-desktop-lxde-vnc:latest

# Устанавливаем пакеты на этапе сборки
# --allow-unauthenticated нужен для обхода проблемы с GPG-ключом Google Chrome
RUN apt-get update --allow-releaseinfo-change || true && \
    apt-get install -y --allow-unauthenticated xdotool python3 && \
    rm -rf /var/lib/apt/lists/*
