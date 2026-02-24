#!/usr/bin/env python3

# from concurrent.futures import ThreadPoolExecutor
import asyncio
import queue
import hashlib

# A simple background manager
class FileManager:
    def __init__(self):
        task_queue = asyncio.Queue()

    
    @classmethod
    async def hashFile(cls, filename, algorithm="sha256"):
        """Calculates the hash of a file in chunks."""
        try:
            loop = asyncio.get_running_loop()
            with open(filename, "rb") as f:
                digest = hashlib.file_digest(f, algorithm)
            return digest.hexdigest()
        except FileNotFoundError:

        async def hash_file(path):
            loop = asyncio.get_running_loop()
            return await loop.run_in_executor(executor, blocking_hash, path)
