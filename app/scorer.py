from pathlib import Path
from catboost import CatBoostClassifier


class Scorer:
    def __init__(self):
        self.model = CatBoostClassifier()
        self.model.load_model(str(Path(__file__).resolve().parents[1] / "model/fraud.cbm"))
        self.names = self.model.feature_names_

    def predict(self, tid, values):
        row = [values[key] for key in self.names]
        score = float(self.model.predict_proba([row], task_type="CPU", thread_count=1)[0, 1])
        return {"transaction_id": tid, "score": score, "fraud_flag": int(score > 0.5)}
