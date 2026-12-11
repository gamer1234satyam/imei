import json
from flask import Flask, request, jsonify
import requests
import re

app = Flask(__name__)

@app.after_request
def add_developer_credit(response):
    if response.content_type and "application/json" in response.content_type:
        try:
            data = response.get_json()
            if isinstance(data, dict):
                data["developer"] = "@cyberrax"
                response.set_data(json.dumps(data))
        except Exception:
            pass
    return response


URL = "https://imeicheck.com/imei-tac-database-info/"

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Content-Type": "application/x-www-form-urlencoded"
}

def extract_details(html):
    imei = re.search(r'IMEI:\s*(\d+)', html)
    brand = re.search(r'Brand:\s*([A-Za-z0-9 ]+)', html)
    model = re.search(r'Model:\s*([A-Za-z0-9]+)', html)
    model_name = re.search(r'Model Name:\s*([A-Za-z0-9 ]+)', html)

    return {
        "imei": imei.group(1) if imei else None,
        "brand": brand.group(1).strip() if brand else None,
        "model": model.group(1) if model else None,
        "model_name": model_name.group(1).strip() if model_name else None
    }

@app.route("/imei", methods=["GET"])
def imei_api():
    imei = request.args.get("imei")

    if not imei:
        return jsonify({"error": "IMEI required"}), 400

    r = requests.post(URL, headers=HEADERS, data={"imei": imei})
    details = extract_details(r.text)

    return jsonify(details)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5456)