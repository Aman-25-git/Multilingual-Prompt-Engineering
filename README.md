# Multilingual Prompt Engineering in Large Language Models

Deploy this folder at the root of a private GitHub repository. In Render choose New > Blueprint, connect that repository, enter ADMIN_EMAIL and a unique ADMIN_PASSWORD, and deploy. The Blueprint creates a free Python web service and generates SECRET_KEY automatically.

Use /admin/login with your chosen credentials. Use /user/register to create a normal account. Use sample data only. SQLite, uploaded files and locally trained models reset when the free service restarts, redeploys or spins down. The app seeds an administrator on a fresh database. Changing the environment password alone does not update an existing database.

For local use set SECRET_KEY, ADMIN_EMAIL and ADMIN_PASSWORD in a private .env file. Install requirements.txt in Python 3.12 and run python start.py.
