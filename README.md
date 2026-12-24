# ArogyaSaathi | Heart health education

[Open the full application](https://prshivashish-arogyasaathi.static.hf.space/) or [try the 13-input form](https://prshivashish-arogyasaathi.static.hf.space/predict.html). Use fictional values only. The model runs locally in the browser. The application does not collect or save health records.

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
