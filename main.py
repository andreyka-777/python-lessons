from typing import Annotated

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from fastapi import FastAPI, Depends

app = FastAPI()

engine=create_async_engine('sqlite+aiosqlite:///books.db')

new_session = async_sessionmaker(engine, expire_on_commit=False)

async def get_session():
       async with new_session() as session:
             yield session

#проброс зависимостей в FastAPI
SessionDep = Annotated[AsyncSession, Depends(get_session)]

class Base(DeclarativeBase): #Родительский класс для моделей базы данных
      pass

class BookModel(Base): # Описание полей таблицы в базе данных.
      __tablename__='books'

      id: Mapped[int] = mapped_column(primary_key=True)
      title: Mapped[str] 
      author: Mapped [str]

@app.post("/setup_database")      
async def setup_database():
        async with engine.begin() as conn:
              await conn.run_sync(Base.metadata.drop_all)
              await conn.run_sync(Base.metadata.create_all)
        return {"message": "База Данных создана"}      


class BookAddSchema(BaseModel):
       title: str
       author: str

class BookSchema(BookAddSchema):
       id: int

#добавляет новую книгу
@app.post("/books") 
async def add_book(data: BookSchema, session : SessionDep):
       newbook = BookModel(
              title=data.title,
              author=data.author,
        )
       session.add(newbook)
       await session.commit()
       return {"OK": True}               


#выводит внесенные книги
@app.get (
        "/books",
        tags=["Книги 📚"],
        summary="Получить список книг"
)
async def get_books(session : SessionDep):
       query_result = select(BookModel)
       result = await session.execute(query_result)
       return result.scalars().all()