# Marks & Spencer storefront + CX Agent Studio assistant

A multi-page Flask demo storefront with Google **CX Agent Studio** (Conversational
Agents / CES) chat-messenger widget embedded as a site-wide AI assistant, built to
run on **Cloud Run**.

## Pages
- `/` — Home (hero, shop-by-category, featured products, assistant callout)
- `/shop` — Product grid, filter via `?category=womenswear|menswear|food|home`
- `/about` — Brand story
- `/contact` — Contact details + assistant prompt

The chat widget is defined once in `templates/base.html`, so it appears on every page.

## Project layout
```
main.py                 Flask app (routes, product data, config)
requirements.txt        Flask, gunicorn, Werkzeug
Dockerfile              Container entrypoint (gunicorn main:app)
templates/              base.html (widget embed) + page templates
static/css, static/js   Styling + mobile nav
```

## Run locally
```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py                   # serves on http://localhost:8080
```

## Configuration
The agent the widget talks to is set by the `CES_DEPLOYMENT_NAME` env var; it
defaults to the deployment baked into `main.py`. Override at deploy time:
```bash
--set-env-vars CES_DEPLOYMENT_NAME="projects/.../deployments/..."
```

## Deploy to Cloud Run (source-based — no local Docker needed)
```bash
# 1. Enable required APIs (once per project)
gcloud services enable run.googleapis.com cloudbuild.googleapis.com \
  artifactregistry.googleapis.com --project gen-ai-guru-gdg-pune

# 2. Build (in Cloud Build) and deploy
gcloud run deploy marks-and-spencers \
  --source . \
  --project gen-ai-guru-gdg-pune \
  --region us-central1 \
  --allow-unauthenticated \
  --quiet
```
The command prints a **Service URL** like `https://marks-and-spencers-<hash>-uc.a.run.app`.

## Finalize widget authentication (required for the chat to load)
The widget uses Google's **hosted token broker** (`enableTokenBroker: true`), so no
backend token code is needed — but the deployment must trust the website's origin:

1. Open the **CX Agent Studio** console → your app/deployment
   (`3e0fe8dc-ee96-4c8f-884c-4d4337548299` / deployment `978b2391-…`).
2. Ensure **public access** is enabled for the deployment.
3. Add the Cloud Run **Service URL** to the deployment's **allowed origins / allowlist**.
4. (Recommended for production) set `enableRecaptcha: true` in `templates/base.html`
   and configure reCAPTCHA.

Docs: https://docs.cloud.google.com/customer-engagement-ai/conversational-agents/ps/deploy/web-widget#configure-authentication

> Note: `url-allowlist="*"` on the `<chat-messenger>` element governs which domains
> may render images **inside the chat** — it is separate from the deployment's
> origin allowlist above.
