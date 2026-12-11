"""Split a generated FreeCAD macro into its head (with __LIB_SOURCE__) and the embedded library source."""
import ast, sys
def split(path):
    s = open(path).read()
    i = s.index('LIB_SOURCE = ') + len('LIB_SOURCE = ')
    tree = ast.parse(s)
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == 'LIB_SOURCE':
            lib = ast.literal_eval(node.value)
            seg = ast.get_source_segment(s, node.value)
            head = s.replace(seg, '__LIB_SOURCE__', 1)
            assert head.replace('__LIB_SOURCE__', repr(lib)) == s, 'round trip failed'
            return head, lib
    raise ValueError('no LIB_SOURCE in ' + path)
if __name__ == '__main__':
    for p in sys.argv[1:]:
        try:
            h, l = split(p); print('OK  ', p, len(h), len(l))
        except Exception as e:
            print('FAIL', p, e)
