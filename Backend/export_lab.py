"""Export only decision rules and fictional fixtures for an offline-capable demo."""
import json
from pathlib import Path
import subprocess
import numpy as np
import pandas as pd

from server import load_model, FE_INPUT_ORDER

ROOT = Path(__file__).resolve().parent
CASES = [[45,0,0,120,180,0,0,170,0,0,0,0,3],
         [52,1,2,135,210,0,1,155,0,1.2,1,1,2],
         [62,1,3,160,280,1,2,145,1,2.3,1,2,7]]


def export():
    bundle = load_model()
    assert bundle["feature_names"] == FE_INPUT_ORDER
    model = bundle["pipeline"]
    rules = []
    for estimator in model.named_steps["clf"].estimators_:
        tree = estimator.tree_
        rules.append([[int(tree.feature[i]), float(tree.threshold[i]),
                       int(tree.children_left[i]), int(tree.children_right[i])]
                      if tree.children_left[i] != -1 else
                      [float(tree.value[i][0][1] / tree.value[i][0].sum())]
                      for i in range(tree.node_count)])
    payload = json.dumps(dict(trees=rules, inputs=CASES, labels=FE_INPUT_ORDER,
                              threshold=bundle["threshold"]), separators=(",", ":"))
    template = (ROOT / "lab.html").read_text(encoding="utf-8")
    logic = template.split("// inference begin")[1].split("// inference end")[0]
    # Exercise all feature combinations reachable through the lab controls in JS.
    examples = []
    for values in CASES:
        for pulse in range(100, 191, 5):
            for oldpeak in range(0, 31):
                row = values.copy()
                row[7], row[9] = pulse, oldpeak / 10
                examples.append(row)
    script = """const {forest, rows}=JSON.parse(require('fs').readFileSync(0,'utf8'));
    """ + logic + """console.log(JSON.stringify(rows.map(predict)));"""
    js = subprocess.run(["node", "-e", script], text=True, check=True, capture_output=True,
                        input='{"forest":' + payload + ',"rows":' + json.dumps(examples) + '}')
    expected = model.predict_proba(pd.DataFrame(examples, columns=FE_INPUT_ORDER))[:, 1]
    actual = np.array(json.loads(js.stdout))
    np.testing.assert_allclose(expected, actual, rtol=0, atol=1e-10)
    # Ship the same tested model to the original full website. Never send inputs to the host.
    js_bundle = "(() => { const forest=" + payload + ";\n" + logic + """
    window.scoreExample = values => {
        if (values.length !== 13 || !values.every(Number.isFinite)) throw Error("Invalid sample");
        const proba = predict(values);
        return {proba, threshold:forest.threshold, prediction:Number(proba>forest.threshold)};
    };
    })();"""
    (ROOT.parent / "frontend" / "classifier.js").write_text(js_bundle, encoding="utf-8")
    print("Browser and sklearn agree on", len(actual), "synthetic inputs")
    (ROOT / "index.html").write_text(template.replace("/*MODEL*/null", payload), encoding="utf-8")


if __name__ == "__main__":
    export()
