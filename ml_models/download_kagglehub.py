import kagglehub
import os
import shutil
import glob

print("=" * 70)
print("DOWNLOADING CIC-DDoS2019 DATASET WITH KAGGLEHUB")
print("=" * 70)

path = kagglehub.dataset_download("dhoogla/cicddos2019")
print("\nDataset downloaded to: " + path)

files = glob.glob(path + "/*")
print("\nFound " + str(len(files)) + " files")

os.makedirs('data/raw/cicddos2019', exist_ok=True)

for f in files:
    dest = os.path.join('data/raw/cicddos2019', os.path.basename(f))
    shutil.copy(f, dest)
    print("   Copied: " + os.path.basename(f))

print("\n" + "=" * 70)
print("DOWNLOAD COMPLETE")
print("Dataset location: data/raw/cicddos2019/")
print("=" * 70)
