from flask import Flask, request, jsonify
import subprocess
import os

app = Flask(__name__)

@app.route("/process/<mode>", methods=["POST"])
def process(mode):
    try:
        # Save uploaded video
        file = request.files["video"]
        file.save("original.mp4")
        
        if mode == "parallel":
            subprocess.run(["python", "main.py"])
            
            # Read processing time with error handling
            try:
                with open("parallel_time.txt") as f:
                    time = f.read()
            except FileNotFoundError:
                time = "Error: Processing failed"

            return jsonify({
                "time": time,
                "video": True,
                "graph": False
            })

        else:
            subprocess.run(["python", "benchmark.py"])
            
            # Read processing time with error handling
            try:
                with open("serial_time.txt") as f:
                    time = f.read()
            except FileNotFoundError:
                time = "Error: Processing failed"

            return jsonify({
                "time": time,
                "video": False,
                "graph": True
            })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)