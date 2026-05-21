from flask import Flask, render_template, request
import requests
import joblib

app = Flask(__name__)

# ML Model
model = joblib.load("salary_predictor.pkl")

# RapidAPI Config
API_KEY = "b170b90fadmshf890d128ba9a172p1e4e23jsnd6ee6b65b16c"
API_HOST = "jsearch.p.rapidapi.com"
API_URL = "https://jsearch.p.rapidapi.com/search"


# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template("index.html")


# ---------------- JOB SEARCH ----------------
@app.route('/jobs', methods=['POST'])
def jobs():
    keyword = request.form.get('keyword', '').strip()

    if not keyword:
        return render_template("jobs.html", jobs=[])

    headers = {
        "X-RapidAPI-Key": API_KEY,
        "X-RapidAPI-Host": API_HOST
    }

    # 🔥 FIXED PARAMS FOR search-v2
    params = {
        "query": keyword,
        "country": "us",
        "date_posted": "all",
        "num_pages": 1
    }

    jobs_list = []

    try:
        response = requests.get(
            API_URL,
            headers=headers,
            params=params,
            timeout=10
        )

        # 🔴 DEBUG (VERY IMPORTANT)
        print("STATUS CODE:", response.status_code)
        print("RESPONSE:", response.text)

        if response.status_code != 200:
            return render_template("jobs.html", jobs=[])

        data = response.json()

        # 🔥 API sometimes returns "data" OR "results"
        job_data = data.get("data") or data.get("results") or []

        if not job_data:
            return render_template("jobs.html", jobs=[])

        for job in job_data:
            jobs_list.append({
                "title": job.get("job_title", "N/A"),
                "company": job.get("employer_name", "N/A"),
                "location": job.get("job_city") or job.get("job_country") or "N/A",
                "link": job.get("job_apply_link", "#")
            })

    except Exception as e:
        print("API ERROR:", str(e))
        return render_template("jobs.html", jobs=[])

    return render_template("jobs.html", jobs=jobs_list)


# ---------------- SALARY PREDICTION ----------------
@app.route('/predict', methods=['GET', 'POST'])
def predict():
    prediction = None

    if request.method == 'POST':
        try:
            experience = int(request.form.get('experience', 0))
            skills = int(request.form.get('skills', 0))
            location = int(request.form.get('location', 0))

            result = model.predict([[experience, skills, location]])
            prediction = round(float(result[0]), 2)

        except Exception as e:
            print("Prediction Error:", e)
            prediction = "Invalid Input"

    return render_template("predict.html", prediction=prediction)


if __name__ == "__main__":
    app.run(debug=True)