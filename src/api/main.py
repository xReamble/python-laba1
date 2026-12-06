"""Маршруты FastAPI для анкет BRFSS 2011."""

import logging
from contextlib import asynccontextmanager
from time import perf_counter
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query, Request

from src.api.config import Settings
from src.api.schemas import FeatureImportance, GroupStats, Health, PredictIn, PredictOut
from src.api.service import SurveyService

LOGGER = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app):
    app.state.survey = SurveyService(Settings.from_env())
    yield


app = FastAPI(title="Сервис анкет BRFSS 2011", version="1.0", lifespan=lifespan)


@app.middleware("http")
async def log_request(request, call_next):
    started = perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        LOGGER.exception(
            "%s %s 500 %.1f мс",
            request.method,
            request.url.path,
            (perf_counter() - started) * 1000,
        )
        raise
    LOGGER.info(
        "%s %s %d %.1f мс",
        request.method,
        request.url.path,
        response.status_code,
        (perf_counter() - started) * 1000,
    )
    return response


@app.get("/health", response_model=Health)
def health(request: Request):
    return request.app.state.survey.health()


@app.get("/groups/{name}/stats", response_model=GroupStats, responses={404: {}})
def group_stats(name: str, request: Request):
    summary = request.app.state.survey.group_stats(name)
    if summary is None:
        raise HTTPException(404, "Группа не найдена")
    return summary


@app.get("/features/top", response_model=list[FeatureImportance])
def top_features(request: Request, limit: Annotated[int, Query(ge=1, le=10)] = 10):
    return request.app.state.survey.top_features(limit)


@app.post("/predict", response_model=PredictOut, responses={503: {}})
def predict(item: PredictIn, request: Request):
    survey = request.app.state.survey
    if survey.model is None:
        raise HTTPException(503, "Модель не загружена. См. раздел «Данные» в README.")
    return survey.predict(item)
