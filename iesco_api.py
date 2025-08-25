from flask import Flask, request, jsonify
import requests
from bs4 import BeautifulSoup
import re

app = Flask(__name__)

def clean_text(s):
    return re.sub(r"\s+", " ", s).strip()

def parse_bill(html):
    """Extracts Units and Amounts from IESCO bill HTML"""
    soup = BeautifulSoup(html, "lxml")
    kv = {}
    for row in soup.find_all("tr"):
        cells = row.find_all(["td","th"])
        if len(cells) >= 2:
            key = clean_text(cells[0].get_text(" "))
            val = clean_text(" ".join(c.get_text(" ") for c in cells[1:]))
            kv[key] = val

    return {
        "Units Consumed": kv.get("Units Consumed"),
        "Amount Payable Within Due Date": kv.get("Amount Payable Within Due Date"),
        "Amount Payable After Due Date": kv.get("Amount Payable After Due Date"),
    }

@app.route("/get_bill", methods=["GET"])
def get_bill():
    ref = request.args.get("ref")
    if not ref:
        return jsonify({"error": "Reference number required"}), 400

    url = "https://bill.pitc.com.pk/iescobill"
    try:
        resp = requests.get(url, params={"reference": ref}, timeout=60)
        resp.raise_for_status()
    except Exception as e:
        return jsonify({"error": f"Failed to fetch bill: {str(e)}"}), 500

    data = parse_bill(resp.text)
    data["Reference No"] = ref
    return jsonify(data)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
