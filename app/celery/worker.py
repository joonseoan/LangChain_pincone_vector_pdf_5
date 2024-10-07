# worker setup (need to take a look at document)
from app.web import create_app

# creating celery app
flask_app = create_app()
celery_app = flask_app.extensions["celery"]
