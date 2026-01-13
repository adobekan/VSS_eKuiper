FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY event_subscriber.py .

# Add simple Flask server to receive events
RUN echo 'from flask import Flask, request, jsonify\n\
from event_subscriber import ChargingEventSubscriber\n\
\n\
app = Flask(__name__)\n\
subscriber = ChargingEventSubscriber()\n\
\n\
@app.route("/event", methods=["POST"])\n\
def receive_event():\n\
    event = request.json\n\
    if event.get("event_type") == "charging_recommendation":\n\
        subscriber.process_event(event.get("data", {}))\n\
    return jsonify({"status": "ok"})\n\
\n\
if __name__ == "__main__":\n\
    print("🎧 Event Subscriber Server Starting...")\n\
    app.run(host="0.0.0.0", port=8001)\n\
' > server.py

EXPOSE 8001

CMD ["python", "server.py"]
