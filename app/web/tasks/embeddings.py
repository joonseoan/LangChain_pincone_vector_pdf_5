from celery import shared_task

from app.web.db.models import Pdf
from app.web.files import download
from app.chat import create_embeddings_for_pdf

# We are applying celery by using decorator to the function
# Now whenever we call this function, rather than immediately calling this function,
# the celery is going to create this job, and then send it over to the worker to be process over there.
# It is like I do not want to run my server, my want to run this function over on the worker.
@shared_task()
def process_document(pdf_id: int):
    pdf = Pdf.find_by(id=pdf_id)
    
    with download(pdf.id) as pdf_path:
        create_embeddings_for_pdf(pdf.id, pdf_path)
