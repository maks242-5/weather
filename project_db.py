from sqlalchemy import String, Float, DateTime, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
import datetime
from urllib.parse import quote_plus
import os

# 1. Налаштування підключення
PGUSER = "postgres"
# quote_plus захищає від помилок, якщо в паролі є символи на кшталт @ або #
PGPASSWORD = quote_plus("salo5252") 
DB_NAME = "web_convertor"

# 2. Рядок підключення з примусовим UTF-8 (лікує UnicodeDecodeError)
DATABASE_URL = f"postgresql+psycopg2://{PGUSER}:{PGPASSWORD}@localhost:5432/{DB_NAME}?client_encoding=utf8"

# 3. Створення Engine з додатковими аргументами для Windows
engine = create_engine(
    DATABASE_URL,
    connect_args={
        'options': '-c client_encoding=utf8'
    },
    echo=False
)

Session = sessionmaker(bind=engine)

class Base(DeclarativeBase):
    pass

# 4. Модель таблиці
class Conversion(Base):
    __tablename__ = 'conversions'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    from_currency: Mapped[str] = mapped_column(String(10))
    to_currency: Mapped[str] = mapped_column(String(10))
    amount: Mapped[float] = mapped_column(Float)
    result: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)

# 5. Функція ініціалізації з виводом реальних помилок
def init_db():
    try:
        # Примусово ставимо кодування для поточної сесії через оточення
        os.environ['PGCLIENTENCODING'] = 'utf-8'
        
        Base.metadata.create_all(engine)
        print("✅ БАЗА ДАНИХ: Підключено успішно, таблиці готові.")
    except Exception as e:
        print("\n❌ ПОМИЛКА ПІДКЛЮЧЕННЯ:")
        print("-" * 30)
        # Якщо пароль невірний, ми побачимо це тут
        print(str(e))
        print("-" * 30)
        print("Порада: Перевір, чи створена база 'web_convertor' в pgAdmin та чи вірний пароль 'postgres'.")

if __name__ == "__main__":
    init_db()