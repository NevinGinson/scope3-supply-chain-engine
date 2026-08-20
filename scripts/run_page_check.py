"""Run ONE Streamlit page through AppTest in an isolated process (pyarrow segfaults if many
AppTest runs share one process). Exit 0 = the page ran with no exception."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from streamlit.testing.v1 import AppTest

at = AppTest.from_file(os.path.join(ROOT, sys.argv[1]), default_timeout=240)
at.run()
if at.exception:
    for e in at.exception:
        print("EXCEPTION:", e.value, file=sys.stderr)
    sys.exit(1)
print(json.dumps({"metrics": len(at.metric), "charts": len(at.get("plotly_chart")),
                  "dataframes": len(at.get("arrow_data_frame")), "markdown": len(at.markdown)}))
