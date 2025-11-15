from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.pool import upsert_pool, get_pool_quantiles
from app.db.session import AsyncSessionLocal
from app.schemas.pool_schema import PoolSchema, PoolPercentSchema

router = APIRouter()


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

@router.post("/pool", response_model=dict, tags=["Pools"])
async def create_or_update_pool(pool: PoolSchema, db: AsyncSession = Depends(get_db)):
    """
    Create or update a pool entry in the database.
    """
    try:
        result = await upsert_pool(db, pool)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/quantile", response_model=dict, tags=["Pools"])
async def get_pool_quantile(pool_percent: PoolPercentSchema, db: AsyncSession = Depends(get_db)):
    """
    Create or update a pool entry in the database.
    """
    try:
        result = await get_pool_quantiles(db, pool_percent)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
