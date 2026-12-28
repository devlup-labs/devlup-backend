# Main Website — Admin Seeding

`seed.py` creates the initial admin user for `main_website` in the MongoDB `users` collection.

## Setup

Make sure `devlup-backend/.env` contains:

```env
MAIN_MONGO_URI=<your-main-website-connection-string>
MAIN_DB_NAME=<your-main-db-name>
MAIN_ADMIN_USERNAME=<admin-email>
MAIN_ADMIN_PASSWORD=<admin-password>
MAIN_SECRET_KEY=<jwt-secret>
MAIN_ALGORITHM=HS256
```

## Usage

Run as a module from the `devlup-backend/` root directory:

```bash
cd devlup-backend
source myenv/bin/activate
python -m server.main_website.seed.seed
```

The script is safe to run multiple times—it skips creation if an admin with `MAIN_ADMIN_USERNAME` already exists.
