import os
import sys
try:
    import polib
except ImportError:
    print('polib not installed', file=sys.stderr)
    sys.exit(2)

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
locale_dir = os.path.join(root, 'locale')
if not os.path.isdir(locale_dir):
    print('No locale directory found at', locale_dir)
    sys.exit(1)

errors = 0
for lang in os.listdir(locale_dir):
    lc_path = os.path.join(locale_dir, lang, 'LC_MESSAGES')
    if not os.path.isdir(lc_path):
        continue
    for fname in os.listdir(lc_path):
        if not fname.endswith('.po'):
            continue
        po_path = os.path.join(lc_path, fname)
        mo_path = os.path.join(lc_path, os.path.splitext(fname)[0] + '.mo')
        try:
            pofile = polib.pofile(po_path)
            pofile.save_as_mofile(mo_path)
            print(f'Compiled {po_path} -> {mo_path}')
        except Exception as e:
            print(f'Failed to compile {po_path}: {e}', file=sys.stderr)
            errors += 1

if errors:
    sys.exit(1)
print('All done')
