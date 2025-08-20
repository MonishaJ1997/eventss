from flask import Flask, request, jsonify
from flask_restful import Api, Resource
from datetime import datetime

app = Flask(__name__)
api = Api(app)

events = []  # In-memory storage
event_id_counter = 1


# Helper: validate date format
def validate_date(date_str):
    try:
        datetime.strptime(date_str, "%Y-%m-%d")  # Expecting YYYY-MM-DD
        return True
    except ValueError:
        return False


class EventList(Resource):
    def get(self):
        return jsonify(events)

    def post(self):
        global event_id_counter
        data = request.get_json()

        # Validation
        if "name" not in data or "date" not in data or "location" not in data:
            return {"error": "Name, date, and location are required"}, 400

        if not validate_date(data["date"]):
            return {"error": "Invalid date format. Use YYYY-MM-DD"}, 400

        new_event = {
            "id": event_id_counter,
            "name": data["name"],
            "date": data["date"],
            "location": data["location"]
        }
        events.append(new_event)
        event_id_counter += 1
        return new_event, 201


class Event(Resource):
    def get(self, event_id):
        event = next((e for e in events if e["id"] == event_id), None)
        if event:
            return event
        return {"error": "Event not found"}, 404

    def put(self, event_id):
        data = request.get_json()
        event = next((e for e in events if e["id"] == event_id), None)

        if not event:
            return {"error": "Event not found"}, 404

        # Update fields if provided
        if "name" in data:
            event["name"] = data["name"]
        if "date" in data:
            if not validate_date(data["date"]):
                return {"error": "Invalid date format. Use YYYY-MM-DD"}, 400
            event["date"] = data["date"]
        if "location" in data:
            event["location"] = data["location"]

        return event, 200

    def delete(self, event_id):
        global events
        event = next((e for e in events if e["id"] == event_id), None)

        if not event:
            return {"error": "Event not found"}, 404

        events = [e for e in events if e["id"] != event_id]
        return {"message": "Event deleted successfully"}, 200
@app.route("/")
def index():
    return {
        "message": "Welcome to the Event API",
        "info": "Use /events to GET all events or POST a new event",
        "example_endpoints": {
            "list_events": "/events",
            "get_event_by_id": "/events/1"
        }
    }


# Register routes
api.add_resource(EventList, "/events")       # GET all, POST new
api.add_resource(Event, "/events/<int:event_id>")  # GET, PUT, DELETE by id

if __name__ == "__main__":
    app.run(debug=True)

