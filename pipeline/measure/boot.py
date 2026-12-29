"""Old measurement chain: same bootstrap as pipeline/boot.py, plus this folder."""
import os,sys
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[os.path.join(ROOT,'pipeline','measure'),os.path.join(ROOT,'pipeline'),ROOT]
os.chdir(ROOT)
