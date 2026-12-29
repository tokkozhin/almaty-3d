"""First import of every pipeline script: run from the repository root, import from pipeline/."""
import os,sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0]=[p for p in(os.path.join(ROOT,'pipeline'),ROOT) if p not in sys.path]
os.chdir(ROOT)
