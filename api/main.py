from flask import Flask, jsonify

app = Flask("finance_assistant_api")


@app.route("/ping")
def ping():
    return jsonify({"OK": True})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
