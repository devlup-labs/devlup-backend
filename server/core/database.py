from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
import os

project_uri = os.getenv("PROJECT_MONGO_URI", "").strip()
main_uri = os.getenv("MAIN_MONGO_URI", "").strip()
shared_uri = project_uri or main_uri or os.getenv("MONGO_URI", "").strip()
if not shared_uri:
    raise RuntimeError("Set PROJECT_MONGO_URI, MAIN_MONGO_URI, or MONGO_URI")

PROJECTS_DB_NAME =os.getenv("PROJECTS_DB_NAME")
MAIN_DB_NAME =os.getenv("MAIN_DB_NAME")

project_uri = project_uri or shared_uri
main_uri = main_uri or shared_uri
projects_client = AsyncIOMotorClient(project_uri)
main_client = projects_client if main_uri == project_uri else AsyncIOMotorClient(main_uri)

projects_db = projects_client[PROJECTS_DB_NAME]
main_db_async = main_client[MAIN_DB_NAME]
main_db_sync = MongoClient(main_uri)[MAIN_DB_NAME]

project_collection = projects_db["projects"]
mentor_collection = projects_db["mentors"]
timeline_collection = projects_db["timeline"]
application_collection = projects_db["applications"]
# preference_collection = projects_db["application_preferences"]
stats_collection = projects_db["stats"]
# page_stats_collection = projects_db["page_stats"]
# project_mentor_collection = projects_db["project_mentors"]
form_fields_collection = projects_db["form_fields"]
projects_user_collection = projects_db["users"]
settings_collection = projects_db["settings"]

main_user_collection = main_db_async["users"]
