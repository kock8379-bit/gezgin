# Yalnızca seslendirme: reklam seslerini indirilebilir hâle getirir (video yerelde birleştirilir).
import glob, os, shutil
os.makedirs('cikti/cekim-ses', exist_ok=True)
for f in glob.glob('ses/reklam-*.wav'):
    shutil.copy(f, 'cikti/cekim-ses/')
print(sorted(os.listdir('cikti/cekim-ses')))
