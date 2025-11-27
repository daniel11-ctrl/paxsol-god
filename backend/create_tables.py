from app.models.database import engine, Base
from app.models.performance import BotPerformance, DailyBotSnapshot
# Import other models to ensure they are registered if needed, though Base is shared
from app.models import user, signal, position, bot_task, user_settings

def create_tables():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully!")

if __name__ == "__main__":
    create_tables()
