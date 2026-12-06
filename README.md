# BloodBank Connect — Class XII Capstone Project

A Python + Streamlit educational prototype for blood donation awareness, adult volunteer-interest registration, official blood-bank information, and a rule-based FAQ assistant.

## Files
- `app.py` — complete Streamlit website
- `requirements.txt` — deployment dependency

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Community Cloud
1. Create a GitHub repository.
2. Upload `app.py` and `requirements.txt` to the repository's `main` branch.
3. Open https://share.streamlit.io/ and sign in with GitHub.
4. Select **Create app**, choose your repository, branch `main`, and main file path `app.py`.
5. Select **Deploy**.

## Important limitations
- This is a school project prototype, not a real blood bank or emergency service.
- The FAQ assistant is rule-based keyword automation, not a trained AI model.
- The database is a local SQLite file. Streamlit Community Cloud local storage may not be durable across restarts/redeployments.
- Do not enter real patient information or publish personal donor contact details.
- Blood compatibility and donor eligibility must only be assessed by qualified professionals at an authorised blood bank.
- The prototype accepts volunteer-interest forms only from adults aged 18+.
