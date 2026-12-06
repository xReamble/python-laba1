"""Контракт API. Коды ответов соответствуют анкете BRFSS."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Days = Annotated[int, Field(ge=0, le=30)]
YesNo = Literal["1", "2"]


class PredictIn(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "age": 52,
                    "sex": "2",
                    "educa": "5",
                    "exerany2": "1",
                    "physhlth": 4,
                    "menthlth": 2,
                    "poorhlth": 1,
                    "state": "6",
                }
            ],
        },
    )

    age: int = Field(ge=18, le=99, description="Возраст в полных годах")
    sex: YesNo = Field(description="Пол по анкете: 1 — мужской, 2 — женский")
    educa: Literal["1", "2", "3", "4", "5", "6"] = Field(
        description="Код уровня образования BRFSS"
    )
    exerany2: YesNo = Field(description="Активность на досуге: 1 — да, 2 — нет")
    physhlth: Days = Field(description="Дней плохого физического самочувствия")
    menthlth: Days = Field(description="Дней плохого психического самочувствия")
    poorhlth: Days = Field(description="Дней ограничения обычной активности")
    state: str = Field(pattern=r"^[1-9][0-9]?$", description="Код территории BRFSS")


class Health(BaseModel):
    status: Literal["ok", "degraded"]
    model_loaded: bool
    rows: int
    model_version: str | None


class GroupStats(BaseModel):
    group: str
    count: int
    median: float | None
    mean: float | None
    missing_share: float


class FeatureImportance(BaseModel):
    feature: str
    importance: float


class ClassProbability(BaseModel):
    code: str
    label: str
    probability: float


class PredictOut(BaseModel):
    code: str
    prediction: str
    probabilities: list[ClassProbability]
    model_version: str
