from flask import Flask, jsonify

app = Flask("finance_assistant_api")


@app.route("/ping")
def ping():
    return jsonify({"OK": True})


app.run()
