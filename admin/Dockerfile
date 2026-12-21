# METIS「網站」目標：BookSwap 金鑰管理後台。網站目標會執行 CMD，平台連到 80 埠。
# 建置時請在 repo 最外層執行：docker build -f admin/Dockerfile .
FROM python:3.12-slim
WORKDIR /app
COPY --chmod=0644 admin/app.py /app/app.py
EXPOSE 80
CMD ["python3", "/app/app.py"]
