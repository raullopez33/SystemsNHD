
# 1) create env
python -m venv .venv
# mac/linux
source .venv/bin/activate
# IF windows (PowerShell) uncomment line below:
# .venv\Scripts\Activate.ps1

# 2) install deps this installs in virtual env
pip install streamlit pandas feedparser reportlab

# 3) run app
streamlit run dashboard.py