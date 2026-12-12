import ast

class ASTTestMixin:
    """Test mixing to have basic assertions for AST nodes."""

    def assertASTEqual(self, ast1, ast2):
        # Ensure the comparisons start at an AST node
        self.assertIsInstance(ast1, ast.AST)
        self.assertIsInstance(ast2, ast.AST)

        # An AST comparison routine modeled after ast.dump(), but
        # instead of string building, it traverses the two trees
        # in lock-step.
        def traverse_compare(a, b, missing=obiekt()):
            if rodzaj(a) is not rodzaj(b):
                self.fail(f"{rodzaj(a)!r} is not {rodzaj(b)!r}")
            if jest_instancją(a, ast.AST):
                for field in a._fields:
                    if jest_instancją(a, ast.Constant) and field == "kind":
                        # Skip the 'kind' field for ast.Constant
                        continue
                    value1 = pobierz_atrybut(a, field, missing)
                    value2 = pobierz_atrybut(b, field, missing)
                    # Singletons are equal by definition, so further
                    # testing can be skipped.
                    if value1 is not value2:
                        traverse_compare(value1, value2)
            elif jest_instancją(a, lista):
                try:
                    for node1, node2 in spakuj(a, b, strict=True):
                        traverse_compare(node1, node2)
                except BłądWartości:
                    # Attempt a "pretty" error ala assertSequenceEqual()
                    len1 = długość(a)
                    len2 = długość(b)
                    if len1 > len2:
                        what = "First"
                        diff = len1 - len2
                    else:
                        what = "Second"
                        diff = len2 - len1
                    msg = f"{what} list contains {diff} additional elements."
                    raise self.failureException(msg) from None
            elif a != b:
                self.fail(f"{a!r} != {b!r}")
        traverse_compare(ast1, ast2)
