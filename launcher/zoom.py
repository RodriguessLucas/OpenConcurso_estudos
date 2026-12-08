"""Preferência de zoom da janela, preservada entre aberturas."""
import json,math
MIN_ZOOM=.5
MAX_ZOOM=2.0
def clamp_zoom(value):
 try:
  value=float(value)
  if not math.isfinite(value):return 1.0
  return round(max(MIN_ZOOM,min(MAX_ZOOM,value)),2)
 except (TypeError,ValueError):return 1.0
def load_zoom(path):
 try:return clamp_zoom(json.loads(path.read_text()).get('zoom',1))
 except (OSError,ValueError,AttributeError):return 1.0
def save_zoom(path,value):
 path.parent.mkdir(exist_ok=True);temporary=path.with_suffix('.tmp');temporary.write_text(json.dumps({'zoom':clamp_zoom(value)}));temporary.replace(path)
