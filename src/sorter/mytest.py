#!/usr/bin/env python3

import hashlib
from types import FunctionType
from PyQt6.QtCore import QRunnable, QThread, QThreadPool, QObject, pyqtSignal, QThreadPool, Slot
from shutil import move

class CancelToken:
    def __init__(self):
        self._canceled = False
    def cancel(self):
        self._canceled = True 
    def resume(self):
        self._canceled = False 
    def is_canceled(self):
        return self._canceled

class FileActions:
    @staticmethod
    def hash(path, token, chunk_size=256 * 16): 
        hasher = hashlib.sha256()
        try:
            with open(path, "rb") as f:
                while True:
                    chunk = f.read(chunk_size)
                    if not chunk:
                        break
                    if token.is_canceled():
                        return None
                    hasher.update(chunk)
                return hasher.hexdigest()
        except:
            # handle this better
            print("err")
            return #
    
    @staticmethod
    def move(src, dest, token): 
        # reimplement, maybe?
        move(src, dest)

class FileJob(QRunnable):
    finished = pyqtSignal(str)

    def __init__(self, callback : FunctionType, *args):
        self.callback = callback
        self.args = args

    def run(self) -> None:
        self.callback(self.args)
        self.finished.emit(result)
        return super().run()
        

# class FileContextWorker(QThread):
#     finished = pyqtSignal(str)
#     def __init__(self, ctx: FileContextManager, token):
#         super().__init__()
#         self.ctx = ctx

#     @Slot()
#     def run(self) -> None:
#         result = self.ctx.hashFile(self.path, self.token)
#         if result:
#             self.finished.emit(result)
#         return super().run()



# class FileContextManager:
#     def __init__(self):
#         pass
    
#     def hashFile(self, filepath, cancel_token: CancelToken, chunk_size=256):
#         """Calculates the hash of a file in chunks."""
#         hasher = hashlib.sha256()
#         try:
#             with open(filepath, "rb") as f:
#                 while True:
#                     chunk = f.read(chunk_size)
#                     if not chunk:
#                         break
#                     if cancel_token.is_canceled():
#                         return None
#                     hasher.update(chunk)
#                 print(hasher.hexdigest())
#                 return hasher.hexdigest()
#         except FileNotFoundError:
#             print("error")
#             return
