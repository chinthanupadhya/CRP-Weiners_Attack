"""
app.py — Flask backend for Wiener's RSA Attack Tool
Run with: python app.py
Visit:    http://localhost:5000
"""
 
from flask import Flask, render_template, request, jsonify
from wieners import wieners_attack, encrypt_message
 
app = Flask(__name__)
 
 
@app.route("/")
def index():
    return render_template("index.html")
 
 
@app.route("/attack", methods=["POST"])
def attack():
    data = request.get_json()
 
    try:
        n = int(data.get("n", "").strip())
        e = int(data.get("e", "").strip())
    except (ValueError, AttributeError):
        return jsonify({"error": "n and e must be valid integers."}), 400
 
    if n <= 0 or e <= 0:
        return jsonify({"error": "n and e must be positive integers."}), 400
 
    ciphertext = None
    raw_ct = data.get("ciphertext", "").strip()
    if raw_ct:
        try:
            ciphertext = int(raw_ct)
        except ValueError:
            return jsonify({"error": "Ciphertext must be an integer."}), 400
 
    result = wieners_attack(n, e, ciphertext)
    return jsonify(result)
 
 
@app.route("/encrypt", methods=["POST"])
def encrypt():
    data = request.get_json()
    try:
        message = data.get("message", "").strip()
        e = int(data.get("e", "").strip())
        n = int(data.get("n", "").strip())
    except (ValueError, AttributeError):
        return jsonify({"error": "Invalid input."}), 400
 
    if not message:
        return jsonify({"error": "Message cannot be empty."}), 400
 
    try:
        ct = encrypt_message(message, e, n)
        # Send as STRING — large integers lose precision in JavaScript JSON parsing
        return jsonify({"ciphertext": str(ct)})
    except ValueError as ex:
        return jsonify({"error": str(ex)}), 400
 
 
if __name__ == "__main__":
    print("\n  Wiener's RSA Attack Tool")
    print("  Running at http://localhost:5000\n")
    app.run(debug=True, port=5000)
