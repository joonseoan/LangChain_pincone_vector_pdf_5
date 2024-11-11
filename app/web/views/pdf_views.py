from flask import Blueprint, g, jsonify
from werkzeug.exceptions import Unauthorized
from app.web.hooks import login_required, handle_file_upload, load_model
from app.web.db.models import Pdf
from app.web.tasks.embeddings import process_document
from app.web import files

bp = Blueprint("pdf", __name__, url_prefix="/api/pdfs")


@bp.route("/", methods=["GET"])
@login_required
def list():
    pdfs = Pdf.where(user_id=g.user.id)

    return Pdf.as_dicts(pdfs)


@bp.route("/", methods=["POST"])
@login_required
@handle_file_upload
def upload_file(file_id, file_path, file_name):
    # receives upload
    res, status_code = files.upload(file_path)
    if status_code >= 400:
        return res, status_code

    # we create a record inside the database
    pdf = Pdf.create(id=file_id, name=file_name, user_id=g.user.id)

    # It creates embeddings by calling `create_embeddings_for_pdf` linked to Pincone
    # `delay` is the one we should do to use job, celery, and worker
    # instead of immediately building the pdf file.
    # Please take a look at `@shared_task()` from celery in process_document
    process_document.delay(pdf.id)

    return pdf.as_dict()


@bp.route("/<string:pdf_id>", methods=["GET"])
@login_required
@load_model(Pdf)
def show(pdf):
    return jsonify(
        {
            "pdf": pdf.as_dict(),
            "download_url": files.create_download_url(pdf.id),
        }
    )
