"""
app.py
------
Flask web application for AI Resume Screening System.
Handles file uploads, text extraction, similarity scoring, and results display.
"""

import csv
import io
import os
import uuid

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)
from werkzeug.utils import secure_filename

from resume_parser import extract_text
from similarity import calculate_similarity, preprocess_text, rank_resumes

# ---------------------------------------------------------------------------
# App configuration
# ---------------------------------------------------------------------------
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "resume-screening-college-project")
app.config["UPLOAD_FOLDER"] = os.path.join(os.path.dirname(__file__), "uploads")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB max upload size

ALLOWED_EXTENSIONS = {"pdf", "docx"}


def allowed_file(filename):
    """Return True if the uploaded file has an allowed extension."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def cleanup_upload_folder():
    """Remove temporary uploaded files after analysis."""
    upload_folder = app.config["UPLOAD_FOLDER"]
    if not os.path.isdir(upload_folder):
        return

    for filename in os.listdir(upload_folder):
        file_path = os.path.join(upload_folder, filename)
        if os.path.isfile(file_path):
            try:
                os.remove(file_path)
            except OSError:
                pass


@app.route("/")
def index():
    """Show the homepage with job description input and resume upload."""
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    """
    Process uploaded resumes and job description, then show ranked results.
    """
    job_description = request.form.get("job_description", "").strip()
    uploaded_files = request.files.getlist("resumes")

    # -------------------- Validation --------------------
    if not job_description:
        flash("Please enter a job description before analyzing.", "error")
        return redirect(url_for("index"))

    valid_files = [f for f in uploaded_files if f and f.filename]
    if not valid_files:
        flash("Please upload at least one resume (PDF or DOCX).", "error")
        return redirect(url_for("index"))

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    cleanup_upload_folder()

    filenames = []
    resume_texts = []
    errors = []

    # -------------------- Parse each resume --------------------
    for uploaded_file in valid_files:
        original_name = uploaded_file.filename

        if not allowed_file(original_name):
            errors.append(f"'{original_name}' is not supported. Use PDF or DOCX only.")
            continue

        safe_name = secure_filename(original_name)
        if not safe_name:
            errors.append(f"Could not process filename for '{original_name}'.")
            continue

        # Add a unique prefix to avoid name collisions
        unique_name = f"{uuid.uuid4().hex}_{safe_name}"
        save_path = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)

        try:
            uploaded_file.save(save_path)
            raw_text = extract_text(save_path)

            if not raw_text.strip():
                errors.append(f"Could not extract text from '{original_name}'.")
                continue

            filenames.append(original_name)
            resume_texts.append(preprocess_text(raw_text))

        except ValueError as exc:
            errors.append(str(exc))
        except Exception:
            errors.append(f"Failed to read '{original_name}'. The file may be corrupted.")
        finally:
            if os.path.exists(save_path):
                os.remove(save_path)

    if not resume_texts:
        for message in errors:
            flash(message, "error")
        if not errors:
            flash("No valid resumes were processed. Please try again.", "error")
        return redirect(url_for("index"))

    # -------------------- Similarity scoring --------------------
    processed_job = preprocess_text(job_description)
    scores = calculate_similarity(processed_job, resume_texts)
    ranked_results = rank_resumes(filenames, scores)

    # Store results in session for CSV download
    session["analysis_results"] = ranked_results
    session["job_description_preview"] = job_description[:200]

    # Show warnings for files that failed while still displaying good results
    for message in errors:
        flash(message, "warning")

    return render_template(
        "results.html",
        results=ranked_results,
        total_resumes=len(ranked_results),
    )


@app.route("/download-csv")
def download_csv():
    """Download the latest analysis results as a CSV file."""
    results = session.get("analysis_results")
    if not results:
        flash("No results available to download. Run an analysis first.", "error")
        return redirect(url_for("index"))

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Rank", "Resume Filename", "Match Percentage", "Recommendation"])

    for row in results:
        writer.writerow([row["rank"], row["filename"], f"{row['score']}%", row["recommendation"]])

    buffer = io.BytesIO()
    buffer.write(output.getvalue().encode("utf-8"))
    buffer.seek(0)

    return send_file(
        buffer,
        mimetype="text/csv",
        as_attachment=True,
        download_name="resume_screening_results.csv",
    )


if __name__ == "__main__":
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    print("Starting Resume Screening System...")
    print("Open http://127.0.0.1:5000 in your browser")
    app.run(debug=True)
