"""Check the staged or committed portfolio surface. No network requests."""
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET
import struct

root = Path(__file__).resolve().parents[1]
files = set(subprocess.check_output(['git', 'ls-files'], cwd=root, text=True).splitlines())
links = diagrams = 0
for path in sorted(files):
    file = root / path
    assert file.is_file() and not file.is_symlink() and file.stat().st_size < 2_000_000, path
    assert file.suffix in {'.md', '.json', '.cs', '.csproj', '.png', '.svg', '.csv', '.py', '.Config', '.yml'} or path in {'.gitignore', '.gitattributes'}, path
    if file.suffix == '.png':
        raw = file.read_bytes()
        assert raw.startswith(b'\x89PNG\r\n\x1a\n') and struct.unpack('>II', raw[16:24]) == (1920, 1080)
        continue
    if file.suffix in {'.svg', '.csproj', '.Config'}:
        ET.parse(file)
    text = file.read_text(encoding='utf8')
    assert not re.search(r'(?i)(?:[a-z]:[\\/]users[\\/]|github_pat_[\w]{20,}|ghp_[\w]{20,})', text), path
    if file.suffix != '.md':
        continue
    assert text.startswith('# ') and text.count(chr(96) * 3) % 2 == 0, path
    for target in re.findall(r'\]\(([^)]+)\)', text):
        resolved = (file.parent / target).resolve().relative_to(root).as_posix()
        assert resolved in files, (path, target)
        links += 1
    for block in text.split(chr(96) * 3 + 'mermaid\n')[1:]:
        diagram = block.split(chr(96) * 3)[0]
        assert diagram.startswith(('flowchart ', 'stateDiagram-v2')) and '-->' in diagram
        diagrams += 1
print(f'{len(files)} tracked files, {links} relative links, {diagrams} Mermaid blocks (structural checks)')
