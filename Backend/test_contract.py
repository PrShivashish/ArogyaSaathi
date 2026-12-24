import unittest
from unittest.mock import patch, Mock
import numpy as np
import server


class Contract(unittest.TestCase):
    def setUp(self):
        self.client = server.app.test_client()

    def test_invalid_inputs_never_call_model(self):
        with patch.object(server, "load_model") as load:
            for data in [[], {}, {"input_list": [1]}, {"input_list": [True]*13},
                         {"input_list": [None]*13}, {"input_list": ["12"]*13}]:
                self.assertEqual(self.client.post("/predict", json=data).status_code, 400)
            load.assert_not_called()

    def test_reordered_schema_and_error_handling(self):
        model = Mock()
        cols = list(reversed(server.FE_INPUT_ORDER))
        cols[cols.index("thalach")] = "thalachh"
        bundle = dict(pipeline=model, feature_names=cols, threshold=0.6)
        def submit():
            return self.client.post("/predict", json={"input_list":list(range(13))})
        with patch.object(server, "load_model", return_value=bundle):
            model.predict_proba.return_value = np.array([[0.4,0.6]])
            self.assertEqual(submit().json["prediction"], 0)
            self.assertEqual(model.predict_proba.call_args.args[0]["thalachh"][0], 7)
            model.predict_proba.return_value = np.array([[0,np.nan]])
            self.assertEqual(submit().status_code, 503)
            cols[0] = "unknown"
            self.assertEqual(submit().status_code, 503)


def test_demo_assets():
    from server import app
    client = app.test_client()
    assert client.get("/demo/predict.html").status_code == 200
    page = client.get("/demo/predict.html").data
    assert b'connect-src \'none\'' in page and b'form-action \'none\'' in page
    assert b'src="classifier.js"' in page
    script = client.get("/demo/script.js").data
    assert b"window.scoreExample(input_list)" in script
    assert b'fetch(' not in script and b'XMLHttpRequest' not in script


def test_real_pipeline_with_synthetic_record():
    server.load_model.cache_clear()
    reply = server.app.test_client().post("/predict", json={
        "input_list": [45, 0, 1, 120, 200, 0, 1, 150, 0, 1.2, 1, 0, 2]
    })
    assert reply.status_code == 200
    assert 0 <= reply.json["proba"] <= 1
    assert reply.json["prediction"] == int(reply.json["proba"] > reply.json["threshold"])
