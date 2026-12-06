# Katherine Gutierrez - Resume Portfolio

A responsive resume and portfolio website developed using Python, Flask, and Bootstrap, and deployed on Render ([https://katherine-cv.onrender.com/](https://katherine-cv.onrender.com/)); it is designed to showcase full-stack experience, technical skills, and educational background, and includes an option for direct CV download. 

<img width="1224" height="760" alt="image" src="https://github.com/user-attachments/assets/f428c38a-a0d8-4c2f-b1a7-abf966482a32" />


## Project structure

```text
katherine_resume_portfolio/
├── app.py                 # Flask application and HTTP routes
├── data.py                # Resume content (kept unchanged)
├── resume_pdf.py          # PDF generation service
├── requirements.txt
├── templates/
│   ├── base.html          # Shared page layout and navigation
│   └── index.html         # Portfolio content
└── static/
    ├── css/styles.css
    ├── js/main.js
    └── images/profile.png
```

## Run locally

Python 3.10 or newer is recommended.

```bash
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000> in your browser.

## Download the resume PDF

The **Download Resume** button requests `GET /download-resume`. Flask builds a fresh PDF from `data.py` and returns it as an attachment. The PDF is not a hard-coded file, so updates to the resume data are reflected in future downloads.

## Theme behavior

The first visit follows `prefers-color-scheme` from the operating system/browser. The theme button lets the visitor override that preference; an explicit choice is saved in local storage.

## Tests

Install the development requirements and run the smoke tests:

```bash
pip install -r requirements-dev.txt
pytest
```

## Production

https://katherine-cv.onrender.com/ 
