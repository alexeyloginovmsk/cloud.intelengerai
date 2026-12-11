import config
from flask import Flask, render_template, json, jsonify, url_for

app = Flask(__name__)









if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=3000)