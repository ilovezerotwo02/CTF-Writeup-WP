import sys
sys.path.insert(0, '.')
import luac2

# re-run dump but write ascii-only
out = luac2.main() if hasattr(luac2, 'main') else None
