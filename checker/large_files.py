import os

# this class stores information about one large file
class LargeFile:
    def __init__(self, path, size_bytes):
        self.path = path
        self.size_bytes = size_bytes
        self.size_mb = round(size_bytes / (1024 * 1024), 2)  # convert bytes to MB


def find_large_files(repo_path, threshold_mb=1.0):

    # convert MB to bytes because os.path.getsize gives size in bytes
    threshold_bytes = threshold_mb * 1024 * 1024

    large_files = []

    # os.walk goes through all folders and files inside the repo
    for root, dirs, files in os.walk(repo_path):

        # we do not want to check inside .git folder, so we remove it
        # dirs[:] changes the list directly so os.walk will skip that folder
        dirs[:] = [d for d in dirs if d != ".git"]

        for filename in files:
            full_path = os.path.join(root, filename)

            try:
                size = os.path.getsize(full_path)
            except OSError:
                # some files cannot be read, just skip them
                continue

            if size >= threshold_bytes:
                # show path relative to repo folder, looks cleaner
                rel_path = os.path.relpath(full_path, repo_path)
                large_files.append(LargeFile(rel_path, size))

    # sort so biggest file comes first
    large_files.sort(key=lambda f: f.size_bytes, reverse=True)
    return large_files
