"""The package is installed (pip install -e .), so it is imported as
ovos_skill_religion_teacher."""
import atexit
import os
import shutil
import sys
import tempfile
from pathlib import Path

# the tests import their helpers from here (pytest runs in importlib mode)
sys.path.insert(0, str(Path(__file__).resolve().parent))

# keep the tests' learners and settings out of the user's folders
_TMP = tempfile.mkdtemp(prefix="religion-teacher-tests-")
atexit.register(shutil.rmtree, _TMP, ignore_errors=True)       # and leave nothing behind
os.environ["XDG_CONFIG_HOME"] = os.path.join(_TMP, "config")
os.environ["XDG_DATA_HOME"] = os.path.join(_TMP, "data")
# The repository root is the package itself (package-dir ""), with relative
# imports in its __init__.py. Keeping pytest's rootdir here stops it from
# importing that __init__.py as a plain module; the tests import the
# installed ovos_skill_religion_teacher (pip install -e .) instead.
