x = 42

def __getattr__(name):
    if name == "dynamic_attr":
        return "from_getattr"
    elif name == "raising_attr":
        raise BłądWartości("from_getattr")
    elif name == "import_error_attr":
        raise BłądImportu(name)
    elif name == "warning_attr":
        import warnings
        warnings.warn("from_getattr", category=OstrzeżenieUżytkownika)
        return "from_warning_attr"
    raise BłądAtrybutu(name)
