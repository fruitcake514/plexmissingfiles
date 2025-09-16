import requests
import os
import xml.etree.ElementTree as ET

# ---- CONFIGURATION ----
PLEX_URL = "http://192.168.1.5:32400"  # Replace with your Plex server URL
PLEX_TOKEN = "xxx"  # Replace with your Plex token
LIBRARY_NAME = "Movies"  # Replace with your Plex movie library name
LOCAL_FOLDER_PATH = "/mnt/plex/Media/Movies"  # Your actual folder path
PLEX_LIBRARY_PATH = "/movies"  # How Plex sees it
VIDEO_EXTENSIONS = (".mp4", ".mkv", ".avi", ".mov")
# -----------------------

def get_plex_movie_paths():
    headers = {"X-Plex-Token": PLEX_TOKEN}
    r = requests.get(f"{PLEX_URL}/library/sections", headers=headers)
    r.raise_for_status()
    root = ET.fromstring(r.content)

    library_key = None
    for directory in root.findall('Directory'):
        if directory.attrib.get('title', '').lower() == LIBRARY_NAME.lower():
            library_key = directory.attrib['key']
            break

    if not library_key:
        raise ValueError(f"Library '{LIBRARY_NAME}' not found on Plex server.")

    r = requests.get(f"{PLEX_URL}/library/sections/{library_key}/all", headers=headers)
    r.raise_for_status()
    root = ET.fromstring(r.content)

    plex_paths = set()
    for video in root.findall('Video'):
        for media in video.findall('Media'):
            for part in media.findall('Part'):
                file_path = part.attrib.get('file')
                if file_path:
                    plex_paths.add(os.path.normpath(file_path))
    return plex_paths

def get_local_movie_paths():
    local_paths = set()
    for root_dir, _, files in os.walk(LOCAL_FOLDER_PATH):
        for filename in files:
            if filename.endswith(VIDEO_EXTENSIONS):
                full_path = os.path.normpath(os.path.join(root_dir, filename))
                # Convert to Plex-style path by replacing the local root with Plex root
                relative_path = full_path.replace(os.path.normpath(LOCAL_FOLDER_PATH), PLEX_LIBRARY_PATH, 1)
                local_paths.add(relative_path)
    return local_paths

def main():
    plex_paths = get_plex_movie_paths()
    local_paths = get_local_movie_paths()

    missing_paths = local_paths - plex_paths

    if missing_paths:
        print("Movies present in local folder but missing in Plex:")
        for path in sorted(missing_paths):
            print(f"- {path}")
    else:
        print("All movies in your folder are present in Plex!")

if __name__ == "__main__":
    main()
