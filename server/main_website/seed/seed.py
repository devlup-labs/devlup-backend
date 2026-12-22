import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

from server.core.database import main_user_collection
from server.core.security import hash_password


async def seed_admin():
    email = os.getenv("MAIN_ADMIN_USERNAME")
    password = os.getenv("MAIN_ADMIN_PASSWORD")

    if not email or not password:
        print("Error: Please set MAIN_ADMIN_USERNAME and MAIN_ADMIN_PASSWORD in your .env file.")
        return

    existing = await main_user_collection.find_one({"role": "admin"})
    if existing:
        print(f"An admin ('{existing['email']}') already exists. Skipping.")
        return

    await main_user_collection.insert_one({
        "email": email,
        "password": hash_password(password),
        "role": "admin",
    })
    print(f"Admin '{email}' created successfully.")


if __name__ == "__main__":
    asyncio.run(seed_admin())
