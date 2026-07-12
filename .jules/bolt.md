## 2024-06-21 - Optimize directory traversal
**Learning:** `os.listdir` followed by `os.path.isdir` results in many redundant `stat` system calls per file, creating a bottleneck for directories with a large number of files.
**Action:** Use `os.scandir` for directory traversal whenever checking file types/attributes is required. It returns an iterator of `os.DirEntry` objects which cache file attributes directly and can be nearly 4x faster for large directories. Note: Since `os.scandir` yields unsorted entries, you will need to sort them manually if order is important.
## 2024-06-26 - Optimize verify_settings API verification
**Learning:** Checking multiple external API keys (Spotify, YouTube, Last.fm) sequentially is a bottleneck, resulting in O(n) delay for n external requests. This is especially true when an array of multiple YouTube API keys needs validation.
**Action:** Use `asyncio.gather()` to make these independent async HTTP requests concurrently. Doing this parallelizes the checks, bringing the verification time down significantly. Always parallelize independent network requests where possible.
