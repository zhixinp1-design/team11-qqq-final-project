# Team 11 QQQ website

**Live app:** https://team11-qqq-next-candle.streamlit.app/

**Repository:** https://github.com/zhixinp1-design/team11-qqq-final-project

A deployment bundle for the verified four-tab Streamlit app. The saved JSON model, summary tables and figures are included. The app never trains or requests market data, and needs no secrets.

## Deploy with Streamlit Community Cloud

1. Put this folder's contents at the root of your chosen GitHub repository.
2. Sign in at https://share.streamlit.io and connect that repository.
3. Choose Create app, select the repository/branch, and set the entrypoint to `app.py`.
4. In Advanced settings select Python 3.12. Leave secrets empty.
5. Deploy and test the public URL in a signed-out/incognito window, including all four tabs and the prediction controls.

Every Community Cloud app receives a `streamlit.app` URL. Availability of a chosen subdomain is checked during deployment; no address is reserved or claimed here.

## Local preview

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Coursework files

This bundle contains the website's runtime assets. The separately delivered complete project contains the executed notebook, report, original dataset and unchanged deck/script. For the coursework bonus repository, also provide the final notebook and any necessary reproduction inputs using the sharing permissions appropriate to your course and data source.

## Verified finding

Logistic accuracy 49.03% (889/1,813), always-up baseline 50.30% (912/1,813). The paired five-session bootstrap interval for the accuracy gap is [-4.30,+1.78] percentage points. Direction accuracy does not measure profitability.

## Notebook reproduction

`Team11_QQQ_Final.ipynb` is the executed final notebook. Its displayed results can be read directly on GitHub. To rerun it, use Python 3.12 and `requirements-notebook.txt`, and copy `data/` plus `input_sha256.json` from the separately submitted complete project into this repository folder. The raw market dataset is not part of the website runtime. The notebook's code, saved outputs and bibliography are included here.

## Public access verification

On December 1, 2026, all four tabs were tested in Google Chrome Incognito without signing in. Changing MACD to 1.80 with the other features at training means produced 52.00% up; switching to the saved training-majority baseline produced 50.92%. Deployment uses Python 3.12 and `app.py` on `main`. See `results/deployment_verification.json` and `SUBMISSION_LINKS.txt`.
