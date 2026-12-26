from flask import Flask, render_template, url_for, jsonify, request
import sys
import logging
import threading
logging.basicConfig(filename='/home/ec2-user/network_app/aws_network_concepts.log', level=logging.INFO)

app = Flask(__name__)

# Object that will hold last connection state
@app.route('/')
def index():
    return render_template('index.html')

if __name__ == "__main__":
    app.run(debug=False)
