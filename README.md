# Wanderly India – AI Trip Planner (Streamlit)

Landing page styled after the Canary Islands site, powered by the 3-agent planner from your notebook.

## Run locally
```
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # add your key
streamlit run app.py
```

## Deploy (Streamlit Community Cloud)
1. Push this folder to a GitHub repo (secrets.toml is git-ignored).
2. share.streamlit.io → New app → pick repo, branch, `app.py`.
3. Advanced settings → Secrets → `GEMINI_API_KEY = "..."`.
4. Deploy.

## Change images
Put `hero.jpg`, `intro.jpg`, `goa.jpg`, `kerala.jpg`, `ladakh.jpg`, `rajasthan.jpg`,
`andaman.jpg`, `culture.jpg` in `assets/`. They override the URLs in `IMAGES` in `app.py`.
