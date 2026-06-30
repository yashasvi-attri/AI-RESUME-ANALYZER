# AI Resume Screening System

A beginner-friendly web application that compares multiple resumes against a job description using basic Natural Language Processing (NLP) techniques. Built as a college project to demonstrate text preprocessing, TF-IDF vectorization, and cosine similarity — **without paid AI APIs or deep learning frameworks**.

---

## Project Overview

Recruiters often receive dozens of resumes for a single job posting. This project automates the first screening step by:

1. Extracting text from uploaded PDF/DOCX resumes
2. Preprocessing the text (lowercase, remove punctuation, stop words)
3. Converting text to TF-IDF vectors
4. Computing cosine similarity between each resume and the job description
5. Ranking candidates from highest to lowest match

Everything runs **locally** on your machine — no internet connection required after setup.

---

## Features

- Upload **multiple resumes** (PDF and DOCX)
- Paste or type a **job description**
- **TF-IDF + Cosine Similarity** scoring
- **Ranked results** with match percentages
- **Recommendation labels** (Excellent, Good, Average, Needs Improvement)
- **Drag-and-drop** file upload
- **Progress bar** during analysis
- **Search** results by filename
- **Download results** as CSV
- **Clear** button to reset the form
- Responsive, modern UI (pure HTML/CSS/JS)

---

## Technologies Used

| Layer      | Technology                          |
|------------|-------------------------------------|
| Frontend   | HTML, CSS, Vanilla JavaScript       |
| Backend    | Python, Flask                       |
| NLP        | NLTK (tokenization, stop words)     |
| ML         | scikit-learn (TF-IDF, cosine sim)   |
| File Parse | PyPDF2, python-docx                 |

**Not used:** OpenAI, Gemini, Claude, LangChain, TensorFlow, PyTorch, or any database.

---

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Steps

1. **Clone or download** this project folder.

2. **Open a terminal** in the project directory:

   ```bash
   cd "AI RESUME ANALYZER"
   ```

3. **(Recommended) Create a virtual environment:**

   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # macOS / Linux
   source venv/bin/activate
   ```

4. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

   NLTK stopwords are downloaded automatically on first run.

---

## How to Run

1. Start the Flask server:

   ```bash
   python app.py
   ```

2. Open your browser and go to:

   ```
   http://127.0.0.1:5000
   ```

3. Paste a job description, upload one or more resumes, and click **Analyze Resumes**.

4. View ranked results on the results page. Optionally download them as CSV.

---

## Project Structure

```
AI RESUME ANALYZER/
│
├── app.py                 # Flask routes and main application
├── requirements.txt       # Python dependencies
├── resume_parser.py       # Extract text from PDF/DOCX files
├── similarity.py          # NLP preprocessing and similarity scoring
│
├── templates/
│   ├── index.html         # Homepage (upload + job description)
│   └── results.html       # Ranked results table
│
├── static/
│   ├── style.css          # Modern UI styling
│   └── script.js          # Drag-drop, file list, progress bar
│
├── uploads/               # Temporary storage for uploaded files
└── README.md
```

---

## How It Works

### 1. Text Extraction (`resume_parser.py`)

- **PDF:** Reads each page with PyPDF2 and joins the text.
- **DOCX:** Reads all paragraphs with python-docx.

### 2. NLP Preprocessing (`similarity.py`)

```
Raw Text → Lowercase → Remove Punctuation → Tokenize → Remove Stop Words
```

### 3. Similarity Calculation

- All documents (job description + resumes) are converted to **TF-IDF vectors**.
- **Cosine similarity** compares the job description vector with each resume vector.
- Scores are converted to percentages (0–100%).

### 4. Recommendation Logic

| Score Range | Recommendation       |
|-------------|----------------------|
| 90 – 100%   | Excellent Match      |
| 80 – 89%    | Good Match           |
| 70 – 79%    | Average Match        |
| Below 70%   | Needs Improvement    |

---

## Screenshots

> Add screenshots of your running application here for your college submission.

| Homepage | Results Page |
|----------|--------------|
| *(screenshot)* | *(screenshot)* |

---

## Error Handling

The application handles common mistakes with friendly messages:

- No resume uploaded
- Empty job description
- Unsupported file format (only PDF and DOCX allowed)
- Empty or unreadable resume files

---

## Future Improvements

- Highlight matching keywords between resume and job description
- Support for `.txt` and `.doc` file formats
- Skill extraction (e.g., Python, Java, SQL) as separate columns
- Export results as PDF report
- Side-by-side resume comparison view
- Lemmatization and n-gram features for better accuracy
- User authentication for multi-user deployment

---

## License

This project is intended for educational purposes. Feel free to use and modify it for college submissions and learning.

---

## Author

College Project — AI Resume Screening System using Basic NLP
