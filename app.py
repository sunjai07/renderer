from flask import Flask, request, render_template, send_from_directory
import os
import subprocess

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        try:
            # 1. Save uploaded video
            file = request.files["video"]
            file.save("original.mp4")

            # 2. Get mode from dropdown (parallel or sequential)
            mode = request.form["mode"]

            # 3. If PARALLEL
            if mode == "parallel":
                subprocess.run(["python", "main.py"])
                
                # Read processing time with error handling
                try:
                    with open("parallel_time.txt") as f:
                        time = f.read()
                except FileNotFoundError:
                    time = "Error: Processing failed"

                return render_template(
                    "index.html",
                    video=True,
                    graph=False,
                    time=time
                )

            # 4. If SEQUENTIAL
            else:
                subprocess.run(["python", "benchmark.py"])
                
                # Read processing time with error handling
                try:
                    with open("serial_time.txt") as f:
                        time = f.read()
                except FileNotFoundError:
                    time = "Error: Processing failed"

                return render_template(
                    "index.html",
                    video=False,
                    graph=True,
                    time=time
                )
        
        except Exception as e:
            return render_template("index.html", error=str(e))

    # First page load
    return render_template("index.html")


@app.route("/video")
def video():
    return send_from_directory(".", "final_parallel.mp4")

@app.route("/graph")
def graph():
    return send_from_directory(".", "benchmark.png")

if __name__ == "__main__":
    app.run(debug=True)