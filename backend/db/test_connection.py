from sqlalchemy import text
from database import engine

with engine.connect() as conn:
    print("Crops in database:", conn.execute(text("SELECT COUNT(*) FROM tbl_Crops")).scalar())
    print("Users in database:", conn.execute(text("SELECT COUNT(*) FROM tbl_Users")).scalar())
