# TRACE — Proof That Survives the Screenshot.

Streamlit frontend for the TRACE image-authenticity platform: landing page, **Sign Image**, **Check Image**, the four-colour **verdict card**, and a **Verdict Guide**.

> **Scope:** frontend, verdict card design, slides and demo flow only. Cryptography, watermarking, fingerprinting, the image registry and verification algorithms belong to teammates and plug in through `backend_connector.py`.

## Install & run

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Opens at http://localhost:8501. Needs Python 3.9+ and Streamlit 1.40 or newer.

## DEMO MODE

While `backend_connector.BACKEND_CONNECTED = False` the app runs in **DEMO MODE**. Results come from `demo_data.py`, are clearly labelled "DEMO MODE" in the UI, and are **not real**: the "signed" download is an unsigned copy, and verdicts do not analyse the image.

On **Check Image**, open *Demo controls (presenter only)* to choose which of the four simulated verdicts appears (or cycle through all four).

## Project layout

```
app.py                  entry point: header, navigation, routing
backend_connector.py    sign_image(image) / check_image(image) — backend plugs in here
services.py             glue: calls backend or demo data, normalises results
demo_data.py            simulated results (DEMO MODE only)
ui/styles.py            all custom CSS (dark theme)
ui/components.py        HTML builders, verdict card, image helpers
ui/verdicts.py          wording for the four verdicts
views/                  home.py, sign.py, check.py, guide.py
.streamlit/config.toml  dark theme settings
```

## Connecting the real backend

1. Implement `sign_image(image)` and `check_image(image)` in `backend_connector.py`. `image` is a `PIL.Image.Image`. Return formats are in each function's docstring:
   - `sign_image` → `{"record_id": str, "signed_image": PIL image or bytes, "signed_at": optional str}`
   - `check_image` → `{"verdict": "VERIFIED"|"MODIFIED"|"MISMATCH"|"UNKNOWN", "record_id": optional str, "signals": optional list of {"label","value","tone"}}`
2. Set `BACKEND_CONNECTED = True`.

Once connected, simulated data is never used; if the backend fails, the UI shows an error rather than inventing a result. No frontend changes are needed.

## Verdicts

| Colour | Verdict | Message |
|---|---|---|
| Green | VERIFIED | The available verification evidence matches the registered image. |
| Yellow | MODIFIED | This image appears to have undergone changes after signing. |
| Red | MISMATCH | The available verification information does not match. |
| Grey | UNKNOWN | We could not establish the image's authenticity with the available evidence. |

Every card includes a **What this does not prove** section and its limitations. TRACE never states that an image is definitely real or AI-generated.

## Demo flow (≈3 minutes)

1. Run `streamlit run app.py` and open **TRACE** (Home).
2. Click **Sign an image** → upload a PNG/JPG on **Sign Image**.
3. Click **Sign Image**.
4. Show the **Record ID**, then click **Download signed image**.
5. Go to **Check Image** in the top navigation.
6. Upload an image (e.g. the downloaded copy or a screenshot of it).
7. Click **Verify Image** → the spinner runs and the verdict card appears. Use *Demo controls* to show the other three colours.
8. Read the card aloud: what the verdict means, then **What this does not prove**. Finish on **Verdict Guide** if time allows.

## Slides

`TRACE_Frontend_Presentation.pptx` — 8 slides with speaker notes: introduction, problem, how it works, Sign page, Check page, four-colour verdicts, what TRACE can/cannot prove, live demo flow. Page visuals are renderings of the app's own HTML/CSS.
