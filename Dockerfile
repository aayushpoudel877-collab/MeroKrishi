FROM node:22-alpine AS frontend
WORKDIR /src/frontend
COPY frontend/package.json ./
RUN npm install --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM python:3.11-slim
ENV PYTHONUNBUFFERED=1 MEROKRISHI_FRONTEND_DIR=/app/frontend/dist
WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ ./
COPY data/raw/crop_recommendation.csv data/raw/kalimati_prices_selected_2013_2021.csv /app/data/raw/
COPY data/live/ /app/data/live/
COPY --from=frontend /src/frontend/dist /app/frontend/dist
RUN python -m scripts.train_crop_model \
    && python -c "from app.ml.crop_service import get_crop_model; print(get_crop_model().version)" \
    && useradd --system --no-create-home merokrishi
USER merokrishi
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
