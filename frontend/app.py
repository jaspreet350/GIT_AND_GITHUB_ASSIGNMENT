from datetime import datetime
import os
from flask import Flask, jsonify, redirect, render_template, request, url_for
import requests

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:9000")

app = Flask(__name__)


def get_day_and_time():
    return (
        datetime.today().strftime("%A"),
        datetime.now().strftime("%H:%M:%S"),
    )


@app.route("/")
def index():
    day_of_week, current_time = get_day_and_time()
    return render_template(
        "index.html",
        day_of_week=day_of_week,
        current_time=current_time,
        error=None,
        form_data={},
    )


@app.route("/submit", methods=["POST"])
def submit():
    form_data = request.form.to_dict()
    day_of_week, current_time = get_day_and_time()

    try:
        response = requests.post(
            f"{BACKEND_URL}/submit",
            json=form_data,
            timeout=10,
        )
        response.raise_for_status()
        return redirect(url_for("success"))
    except requests.HTTPError as exc:
        detail = ""
        try:
            detail = exc.response.json().get("error", "")
        except ValueError:
            detail = exc.response.text
        error_msg = detail or f"Backend returned status {exc.response.status_code}."
        return render_template(
            "index.html",
            day_of_week=day_of_week,
            current_time=current_time,
            error=error_msg,
            form_data=form_data,
        ), 200
    except requests.RequestException as exc:
        return render_template(
            "index.html",
            day_of_week=day_of_week,
            current_time=current_time,
            error=f"Could not reach backend service: {exc}",
            form_data=form_data,
        ), 200


@app.route("/todo", methods=["GET", "POST"])
def todo():
    message = None
    error = None
    form_data = {}

    if request.method == "POST":
        form_data = {
            "itemId": request.form.get("itemId", "").strip(),
            "itemUuid": request.form.get("itemUuid", "").strip(),
            "itemHash": request.form.get("itemHash", "").strip(),
            "itemName": request.form.get("itemName", "").strip(),
            "itemDescription": request.form.get("itemDescription", "").strip(),
        }
        try:
            response = requests.post(
                f"{BACKEND_URL}/submittodoitem",
                json=form_data,
                timeout=10,
            )
            response.raise_for_status()
            data = response.json() if response.content else {}
            message = data.get("message", "To-Do item submitted successfully")
        except requests.HTTPError as exc:
            detail = ""
            try:
                detail = exc.response.json().get("error", "")
            except ValueError:
                detail = exc.response.text
            error = detail or f"Backend returned status {exc.response.status_code}."
        except requests.RequestException as exc:
            error = f"Could not reach backend service: {exc}"

    return render_template(
        "todo.html",
        message=message,
        error=error,
        form_data=form_data,
    )
    


@app.route("/success")
def success():
    return render_template("success.html", message="Data submitted successfully")


@app.route("/get-data")
def get_data():
    response = requests.get(f"{BACKEND_URL}/view", timeout=10)
    response.raise_for_status()
    return jsonify(response.json())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)