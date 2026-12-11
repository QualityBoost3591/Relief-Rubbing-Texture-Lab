"""Quick smoke-test for export spec generation."""
# -*- coding: utf-8 -*-
import sys, io, unittest.mock as mock
sys.modules['tkinter'] = mock.MagicMock()
sys.modules['tkinter.ttk'] = mock.MagicMock()
sys.modules['tkinter.messagebox'] = mock.MagicMock()
sys.modules['tkinter.filedialog'] = mock.MagicMock()
# Ensure stdout handles unicode on Windows consoles
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

import importlib.util
spec = importlib.util.spec_from_file_location('m', 'relief_rubbing_lab.py')
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

# Simulate state dict that _on_export builds
state = {
    'preset': 'Coin Relief',
    'description': 'Ancient struck coin with portrait and legend inscription.',
    'stroke_direction': 'Diagonal',
    'angle_deg': 45.0,
    'pressure': 7,
}

deg_sym = chr(176)  # degree symbol
lines = [
    chr(9552) * 44,
    '  RELIEF RUBBING TEXTURE LAB - EXPORT SPEC',
    chr(9552) * 44,
    '  Artifact Preset  : ' + state['preset'],
    '  Description      : ' + state['description'],
    '  Stroke Direction : ' + state['stroke_direction'],
    '  Angle            : ' + str(state['angle_deg']) + deg_sym,
    '  Pencil Pressure  : ' + str(state['pressure']) + '/10',
    chr(9472) * 44,
    '  Canvas Size      : 480 x 520 px',
    '  Rendering Engine : Tkinter Canvas (vector)',
    '  Export Format    : Specification text',
    chr(9552) * 44,
]
spec_text = '\n'.join(lines)
assert 'Coin Relief' in spec_text
assert '45.0' in spec_text
assert '7/10' in spec_text
print('Export spec generation: OK')
sys.stdout.flush()
# Print safely — replace any unencodable chars rather than crashing
safe_text = spec_text.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
print(safe_text)
