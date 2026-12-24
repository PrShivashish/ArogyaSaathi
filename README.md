# ArogyaSaathi | Heart health education

[**Open the application**](https://prshivashish-arogyasaathi.static.hf.space/) · [**Compare fictional cases**](https://prshivashish-arogyasaathi.static.hf.space/predict.html) · [**Explore tree votes**](https://prshivashish-arogyasaathi-lab.static.hf.space/) · [Live checks](https://github.com/PrShivashish/ArogyaSaathi/actions/workflows/live-check.yml)

How do individual decision trees contribute to a classifier’s score? Start with a fictional case, change one input and compare the result with the two fixed examples. The public app runs the model in your browser. It does not save or upload the form values.

**For education only.** Use fictional values. Model scores do not estimate your personal risk or provide a diagnosis.

<details>
<summary><strong>Reproduce a browser check</strong></summary>

Choose **Example A**, then **Calculate score**. Repeat with **Example B**. The deployed examples returned 18.0% and 70.0% in the desktop and mobile checks. An out-of-range entry should hide the previous result. Reset clears the form.

[Browser checks](Backend/browser_check.py) · [Model export](Backend/export_lab.py) · [Input validation](Backend/test_contract.py)

</details>

<details>
<summary><strong>Privacy and availability checks</strong></summary>

The form's content security policy blocks network connections and form submission. The [browser test](Backend/browser_check.py) also checks that scoring makes no network requests.

Run `python Backend/live_check.py` to check the deployed form, model assets and lab. Add `--sample` to repeat the read-only sample. All 24 warm requests to the home and form pages succeeded at concurrency three (median 441 ms, p95 1,207 ms). These timings measure page delivery only.

</details>

Run the export below to generate `frontend/classifier.js`, then serve the entire `frontend` directory as static files. The separate algorithm lab remains available below.

[Open the interactive demo](https://prshivashish-arogyasaathi-lab.static.hf.space/) · [Source repository](https://github.com/PrShivashish/ArogyaSaathi)

**Educational software only.** This project illustrates how a classifier responds to selected inputs. Its output is a model score, not a personal risk estimate. No clinical validation, regulatory approval, privacy certification or suitability for medical decisions has been established. Use fictional examples only.

## Explore the model

Choose one of three fictional cases and adjust two numeric inputs. The grid shows the votes of the 100 decision trees. The classifier averages their outputs and assigns class 1 only when the mean exceeds 0.40. The threshold is part of this project and has no established clinical meaning.

The public lab runs the decision rules in the browser. It has no form submission, account, database connection or inference API. Hosting infrastructure can still process normal page requests. The deployment contains the tree rules, labels and fictional examples. It does not include training rows, patient records, pickle files or credentials.

## Rebuild and verify

Use a clean environment with Python 3.12 and Node.js. From the repository root run the following.

```sh
cd Backend
python -m pip install -r requirements.txt pytest
python -m pytest -q test_contract.py
python export_lab.py
```

Open the generated index.html in your browser. The export fits the same pipeline as server.py, serialises the trees, then runs the browser inference function in Node. It compares the outputs with scikit-learn for 3 cases × 19 heart-rate settings × 31 oldpeak settings. All 1,767 results must agree within an absolute tolerance of 1e-10 before export. This verifies implementation consistency. It does not establish diagnostic accuracy.

## Local API

Run `python server.py` and visit `http://127.0.0.1:5000/demo/predict.html` for the original local form. The /predict endpoint accepts a JSON object containing input_list with 13 finite numbers in FE_INPUT_ORDER. Validation checks shape and numeric types only. An unavailable model returns HTTP 503. Keep this development server local.

The server uses Backend/raw_merged_heart_dataset.csv, removes duplicate rows and stratifies a 75/25 split with seed 42. It trains on the training partition. The old project notes attributed the merged dataset to the UCI heart disease collections. Verify provenance, permissions, labels and feature encodings before reuse. Earlier reports may use different splits. Do not load historical binary model artefacts or use the checked-in Windows environment.

Maintained by [@PrShivashish](https://github.com/PrShivashish). The [earlier project notes](https://github.com/PrShivashish/ArogyaSaathi/blob/64aba71/README.md) are retained in Git history. Their clinical, security and performance claims are superseded by the scope above.
