"""Lance la partition du film en cours : CW_FILM=<dossier> python3 music.py (exécute <dossier>/score.py)."""
import os, sys, runpy
WORK = os.environ.get('CW_FILM', '/home/claude/work')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, WORK)
runpy.run_path(f'{WORK}/score.py', run_name='__main__')
