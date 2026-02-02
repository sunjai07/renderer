import time, os, multiprocessing
import matplotlib.pyplot as plt
from moviepy.editor import VideoFileClip
from moviepy.video.fx import all as vfx

SEGMENTS = 7

def process(i, outdir):
    try:
        clip = VideoFileClip(f"segments/part{i}.mp4")
        clip = clip.resize(0.8).fx(vfx.blackwhite)
        clip.write_videofile(f"{outdir}/part{i}.mp4", audio=False, verbose=False, logger=None)
        clip.close()
    except Exception as e:
        print(f"Error processing segment {i}: {e}")

if __name__ == "__main__":
    multiprocessing.freeze_support()

    try:
        # -------- SERIAL --------
        os.makedirs("serial", exist_ok=True)
        print("Running serial processing...")
        t0 = time.time()
        for i in range(SEGMENTS):
            process(i, "serial")
        serial_time = time.time() - t0

        # -------- PARALLEL --------
        os.makedirs("parallel", exist_ok=True)
        print("Running parallel processing...")
        t0 = time.time()
        with multiprocessing.Pool(SEGMENTS) as p:
            p.starmap(process, [(i, "parallel") for i in range(SEGMENTS)])
        parallel_time = time.time() - t0

        # Save serial time for UI
        with open("serial_time.txt", "w") as f:
            f.write(str(round(serial_time, 2)))

        print(f"\nSerial: {round(serial_time, 2)} sec")
        print(f"Parallel: {round(parallel_time, 2)} sec")
        print(f"Speedup: {round(serial_time / parallel_time, 2)}x")

        # -------- GRAPH --------
        plt.figure(figsize=(8, 6))
        plt.bar(["Serial", "Parallel"], [serial_time, parallel_time], color=['#ff6b6b', '#4ecdc4'])
        plt.ylabel("Time (seconds)", fontsize=12)
        plt.title("Serial vs Parallel Video Rendering", fontsize=14, fontweight='bold')
        plt.grid(axis='y', alpha=0.3)
        
        # Add value labels on bars
        for i, v in enumerate([serial_time, parallel_time]):
            plt.text(i, v + 0.5, f"{round(v, 2)}s", ha='center', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig("benchmark.png", dpi=150)
        plt.close()
        
        print("\nBenchmark complete! Graph saved to benchmark.png")

    except Exception as e:
        print(f"Error during benchmark: {e}")