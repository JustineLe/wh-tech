import logging
import math
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from fastapi import HTTPException

from app.models.pool import Pool
from app.schemas.pool_schema import PoolSchema, PoolPercentSchema


logger = logging.getLogger("pool")


async def upsert_pool(db: AsyncSession, pool_create: PoolSchema) -> dict:
    pool_check = select(Pool).where(Pool.poolID == pool_create.poolID)
    result = await db.execute(pool_check)
    existing_pool = result.scalars().first()
    status = ""

    if existing_pool:
        existing_pool.poolValues = pool_create.poolValues
        status = "updated"
        await db.commit()
        logger.info(f"Pool with ID {pool_create.poolID} updated.")
    else:
        new_pool = Pool(
            poolID=pool_create.poolID,
            poolValues=pool_create.poolValues
        )
        db.add(new_pool)
        status = "created"
        await db.commit()
        logger.info(f"Pool with ID {pool_create.poolID} created.")
    
    return {"status": status, "poolID": pool_create.poolID}


async def get_pool_quantiles(db: AsyncSession, poll_percentage: PoolPercentSchema) -> dict:
    input_pool_id = poll_percentage.poolID
    pool_check = select(Pool).where(Pool.poolID == input_pool_id)
    result = await db.execute(pool_check)
    existing_pool = result.scalars().first()

    if not existing_pool:
        raise HTTPException(status_code=404, detail=f"Pool with ID {input_pool_id} does not exist.")

    values = existing_pool.poolValues

    if not values:
        raise ValueError(f"Pool with ID {input_pool_id} has no values.")

    sorted_values = sorted(values)
    n = len(sorted_values)

    quantile_idx = (poll_percentage.percentile / 100) * n

    position = math.ceil(quantile_idx)

    if position > n:
        logger.error(f"Quantile index {quantile_idx} out of range for poolID {input_pool_id} with {n} values.")
        raise HTTPException(status_code=400, detail="Percentile results in an out-of-range index.")
    quantiles = sorted_values[position - 1]

    return {"poolValues_count": n, "quantile": quantiles}
