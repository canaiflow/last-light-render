import os, shutil
from google.colab import files

d = "/content/out/deliver"
if os.path.isdir(d):
    shutil.make_archive("/content/deliver", "zip", d)
    files.download("/content/deliver.zip")
    print("download requested")
else:
    print("no deliver folder")
