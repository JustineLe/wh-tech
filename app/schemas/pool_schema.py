from pydantic import BaseModel, field_validator
from typing import List


class PoolSchema(BaseModel):
    poolID: int
    poolValues: List[int]

    model_config = {
        "json_schema_extra": {
            "example": {
                "poolID": 1,
                "poolValues": [1, 2, 6, 8]
            }
        }
    }

    @field_validator("poolValues")
    @classmethod
    def validate_values(cls, v):
        if any(i <= 0 for i in v):
            raise ValueError("poolValues must contain only positive integers")
        if not all(isinstance(i, int) for i in v):
            raise ValueError("poolValues must contain only integers")
        if len(v) == 0:
            raise ValueError("poolValues must not be empty")
        return v


class PoolPercentSchema(BaseModel):
    poolID: int
    percentile: float

    model_config = {
        "json_schema_extra": {
            "example": {
                "poolID": 1,
                "percentile": 99.5
            }
        }
    }

    @field_validator("percentile")
    @classmethod
    def validate_percentile(cls, v):
        if not (0 < v < 100):
            raise ValueError("percentile must be between 0 and 100 (exclusive)")
        return v
