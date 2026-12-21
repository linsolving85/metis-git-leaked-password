# METIS「Linux 主機」目標：BookSwap 專案的開發電腦。平台會讓容器保持運作，所以不需要 CMD。
# 建置時請在 repo 最外層執行：docker build -f laptop/Dockerfile .
FROM debian:stable-slim

ENV LANG=C.UTF-8 LC_ALL=C.UTF-8 LESSCHARSET=utf-8 LESS=-FRX

# 開終端機直接在專案資料夾，不印歡迎畫面（簡易模式）
RUN apt-get update && apt-get install -y --no-install-recommends git less \
    && rm -rf /var/lib/apt/lists/* \
    && useradd -m -s /bin/bash student \
    && echo 'cd ~/bookswap' >> /home/student/.bashrc \
    && echo "bind 'set enable-bracketed-paste off'" >> /home/student/.bashrc \
    && echo 'export LANG=C.UTF-8 LC_ALL=C.UTF-8 LESSCHARSET=utf-8 LESS=-FRX' >> /home/student/.bashrc

COPY --chown=student:student --chmod=0644 laptop/home/notes.txt laptop/home/guide /home/student/
COPY --chmod=0755 laptop/build/make-repo.sh /tmp/make-repo.sh
USER student
RUN /tmp/make-repo.sh
USER root
RUN rm /tmp/make-repo.sh
