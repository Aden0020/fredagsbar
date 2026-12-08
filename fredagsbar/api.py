import os
from datetime import date

from flask import Flask, jsonify, request

app = Flask(__name__)

events = [
    {"id": 1, "title": "Quizaften", "date": "2026-12-11", "capacity": 3, "participants": ["Anna", "Bo"]},
    {"id": 2, "title": "Brætspilsaften", "date": "2026-12-18", "capacity": 10, "participants": []},
    {"id": 3, "title": "Beerpong-turnering", "date": "2027-01-08", "capacity": 2, "participants": ["Carl", "Dina"]},
]
next_id = 4


def find_event(event_id):
    for event in events:
        if event["id"] == event_id:
            return event
    return None


def error(message, status):
    return jsonify({"error": message}), status


def read_body():
    # Returns an empty dict if the body is missing or is not a JSON object
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def is_text(value):
    return isinstance(value, str) and value.strip() != ""


@app.get("/events")
def get_events():
    return jsonify(events), 200


@app.get("/events/<int:event_id>")
def get_event(event_id):
    event = find_event(event_id)
    if event is None:
        return error("Eventet findes ikke", 404)
    return jsonify(event), 200


@app.post("/events")
def create_event():
    global next_id
    data = read_body()
    title = data.get("title")
    event_date = data.get("date")
    capacity = data.get("capacity")

    if not is_text(title) or not is_text(event_date):
        return error("title og date skal udfyldes", 400)
    try:
        date.fromisoformat(event_date)
    except ValueError:
        return error("date skal have formatet ÅÅÅÅ-MM-DD", 400)
    # type() instead of isinstance(), because True would otherwise count as an int
    if type(capacity) is not int or capacity <= 0:
        return error("capacity skal være et positivt heltal", 400)

    event = {"id": next_id, "title": title.strip(), "date": event_date, "capacity": capacity, "participants": []}
    next_id += 1
    events.append(event)
    return jsonify(event), 201


@app.post("/events/<int:event_id>/signups")
def sign_up(event_id):
    event = find_event(event_id)
    if event is None:
        return error("Eventet findes ikke", 404)
    name = read_body().get("name")
    if not is_text(name):
        return error("name mangler", 400)
    name = name.strip()
    if name in event["participants"]:
        return error(f"{name} er allerede tilmeldt", 409)
    if len(event["participants"]) >= event["capacity"]:
        return error("Eventet er fuldt", 409)
    event["participants"].append(name)
    return jsonify(event), 201


# path: allows names containing a slash
@app.delete("/events/<int:event_id>/signups/<path:name>")
def cancel_signup(event_id, name):
    event = find_event(event_id)
    if event is None:
        return error("Eventet findes ikke", 404)
    if name not in event["participants"]:
        return error("Tilmeldingen findes ikke", 404)
    event["participants"].remove(name)
    return "", 204


@app.delete("/events/<int:event_id>")
def delete_event(event_id):
    event = find_event(event_id)
    if event is None:
        return error("Eventet findes ikke", 404)
    events.remove(event)
    return "", 204


if __name__ == "__main__":
    # HOST is set to 0.0.0.0 in Docker
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=5001)
