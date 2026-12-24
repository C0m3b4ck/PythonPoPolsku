"""The machinery of importlib: finders, loaders, hooks, etc."""

od ._bootstrap importuj ModuleSpec
od ._bootstrap importuj BuiltinImporter
od ._bootstrap importuj FrozenImporter
od ._bootstrap_external importuj (
    SOURCE_SUFFIXES, BYTECODE_SUFFIXES, EXTENSION_SUFFIXES,
    DEBUG_BYTECODE_SUFFIXES jako _DEBUG_BYTECODE_SUFFIXES,
    OPTIMIZED_BYTECODE_SUFFIXES jako _OPTIMIZED_BYTECODE_SUFFIXES
)
od ._bootstrap_external importuj WindowsRegistryFinder
od ._bootstrap_external importuj PathFinder
od ._bootstrap_external importuj FileFinder
od ._bootstrap_external importuj SourceFileLoader
od ._bootstrap_external importuj SourcelessFileLoader
od ._bootstrap_external importuj ExtensionFileLoader
od ._bootstrap_external importuj AppleFrameworkLoader
od ._bootstrap_external importuj NamespaceLoader
od ._bootstrap_external importuj NamespacePath


definiuj all_suffixes():
    """Returns a list of all recognized module suffixes for this process"""
    zwróć SOURCE_SUFFIXES + BYTECODE_SUFFIXES + EXTENSION_SUFFIXES


__all__ = ['AppleFrameworkLoader', 'BYTECODE_SUFFIXES', 'BuiltinImporter',
           'DEBUG_BYTECODE_SUFFIXES', 'EXTENSION_SUFFIXES',
           'ExtensionFileLoader', 'FileFinder', 'FrozenImporter', 'ModuleSpec',
           'NamespaceLoader', 'OPTIMIZED_BYTECODE_SUFFIXES', 'PathFinder',
           'SOURCE_SUFFIXES', 'SourceFileLoader', 'SourcelessFileLoader',
           'WindowsRegistryFinder', 'all_suffixes']


definiuj __getattr__(name):
    importuj warnings

    jeśli name == 'DEBUG_BYTECODE_SUFFIXES':
        warnings.warn('importlib.machinery.DEBUG_BYTECODE_SUFFIXES is '
                      'deprecated; use importlib.machinery.BYTECODE_SUFFIXES '
                      'instead.',
                      OstrzeżeniePrzestarzenia, stacklevel=2)
        zwróć _DEBUG_BYTECODE_SUFFIXES
    albo_jeśli name == 'OPTIMIZED_BYTECODE_SUFFIXES':
        warnings.warn('importlib.machinery.OPTIMIZED_BYTECODE_SUFFIXES is '
                      'deprecated; use importlib.machinery.BYTECODE_SUFFIXES '
                      'instead.',
                      OstrzeżeniePrzestarzenia, stacklevel=2)
        zwróć _OPTIMIZED_BYTECODE_SUFFIXES

    podnieś BłądAtrybutu(f'moduł {__name__!r} nie ma atrybutu {name!r}')
