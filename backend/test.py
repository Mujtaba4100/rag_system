import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text  # <-- important

DATABASE_URL = "postgresql+asyncpg://postgres:password@localhost:5432/rag_chatbot"

engine = create_async_engine(DATABASE_URL, echo=True)

async def test():
    async with engine.begin() as conn:
        # Wrap raw SQL in text()
        result = await conn.execute(text("SELECT 1"))
        print(result.scalar())

asyncio.run(test())
