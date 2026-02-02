import os
import time
import multiprocessing
from moviepy.editor import VideoFileClip, concatenate_videoclips

VIDEO_FILE = "original.mp4"
SEGMENTS = 7
OUTPUT = "final_parallel.mp4"

# -------------------------------
# FILTER FUNCTION (must be outside main)
# -------------------------------
def process_segment(i):
    try:
        clip = VideoFileClip(f"segments/part{i}.mp4")
        from moviepy.video.fx import all as vfx
        clip = clip.resize(0.8).fx(vfx.blackwhite)
        clip.write_videofile(f"processed/part{i}.mp4", codec="libx264", audio=False, verbose=False, logger=None)
        clip.close()
    except Exception as e:
        print(f"Error processing segment {i}: {e}")

# -------------------------------
# MAIN PROGRAM
# -------------------------------
def main():
    os.makedirs("segments", exist_ok=True)
    os.makedirs("processed", exist_ok=True)

    print("Splitting video...")

    try:
        video = VideoFileClip(VIDEO_FILE)
        duration = video.duration
        segment_length = duration / SEGMENTS

        for i in range(SEGMENTS):
            start = i * segment_length
            end = start + segment_length
            clip = video.subclip(start, end)
            clip.write_videofile(f"segments/part{i}.mp4", codec="libx264", audio=False, verbose=False, logger=None)

        video.close()

        print("Processing in parallel...")
        start_time = time.time()

        with multiprocessing.Pool(processes=SEGMENTS) as pool:
            pool.map(process_segment, range(SEGMENTS))

        end_time = time.time()

        print("Merging video...")

        clips = [VideoFileClip(f"processed/part{i}.mp4") for i in range(SEGMENTS)]
        final = concatenate_videoclips(clips)
        final.write_videofile(OUTPUT, codec="libx264", audio=False)

        for c in clips:
            c.close()
        final.close()

        print("\n==============================")
        print("PARALLEL RENDERING COMPLETE")
        print("==============================")
        print(f"Segments Used   : {SEGMENTS}")
        processing_time = round(end_time - start_time, 2)

        # Save processing time to file (NOW PROPERLY INDENTED)
        with open("parallel_time.txt", "w") as f:
            f.write(str(processing_time))

        print(f"Processing Time : {processing_time} sec")
        print(f"Output File     : {OUTPUT}")
        print("==============================")

    except FileNotFoundError:
        print(f"Error: {VIDEO_FILE} not found!")
    except Exception as e:
        print(f"Error during processing: {e}")

# -------------------------------
# Windows multiprocessing fix
# -------------------------------
if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
