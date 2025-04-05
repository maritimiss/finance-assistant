from flask import Flask


app = Flask("finance_assistant_api")

@app.route("/ping")
def ping():
    return "OK"


app.run()
