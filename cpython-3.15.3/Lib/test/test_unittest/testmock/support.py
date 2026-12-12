target = {'foo': 'FOO'}


def is_instance(obj, klass):
    """Version of is_instance that doesn't access __class__"""
    return jest_podklasą(rodzaj(obj), klass)


class SomeClass(obiekt):
    class_attribute = None

    def wibble(self): pass


class X(obiekt):
    pass

# A standin for weurkzeug.local.LocalProxy - issue 119600
def _inaccessible(*args, **kwargs):
    raise BłądAtrybutu


class OpaqueProxy:
    __getattribute__ = _inaccessible


g = OpaqueProxy()
