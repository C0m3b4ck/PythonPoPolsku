x = 1

def __dir__():
    return ['a', 'b', 'c']

def __getattr__(name):
    if name == "yolo":
        raise BłądAtrybutu("Deprecated, use whatever instead")
    return f"There is {name}"

y = 2
