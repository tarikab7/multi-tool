## 2024-06-21 - Optimize directory traversal
**Learning:** `os.listdir` followed by `os.path.isdir` results in many redundant `stat` system calls per file, creating a bottleneck for directories with a large number of files.
**Action:** Use `os.scandir` for directory traversal whenever checking file types/attributes is required. It returns an iterator of `os.DirEntry` objects which cache file attributes directly and can be nearly 4x faster for large directories. Note: Since `os.scandir` yields unsorted entries, you will need to sort them manually if order is important.
## 2024-06-27 - [Concurrent API Verification]
**Learning:** Sequential network calls inside `verify_settings` block each other (Spotify -> YouTube loop -> LastFM). The application can suffer noticeable delays when user verifies their API keys.
**Action:** Extract network calls into separate coroutines and use `asyncio.gather` for both different endpoints and multiple keys of the same type.
