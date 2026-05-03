from fastapi import FastAPI, Query
from model import predict as model_predict

app = FastAPI()


@app.get("/")
def home():
    return {"message": "AI Transport API Running 🚀"}


@app.get("/predict")
def get_prediction(
    station: str = Query(...),
    hour: int = Query(...),
    day: str = Query(...)
):
    try:
        result = model_predict(station, hour, day)

        # 🔥 ensure dict response
        if not isinstance(result, dict):
            return {"error": "Invalid model response"}

        return {
            "crowd": int(result.get("crowd", 0)),
            "rain": int(result.get("rain", 0)),
            "holiday": int(result.get("holiday", 0)),
            "suggestion": result.get("suggestion", ""),
            "time_category": result.get("time_category", ""),
            "trend": result.get("trend", [])
        }

    except Exception as e:
        print("ERROR:", e)
        return {"error": str(e)}