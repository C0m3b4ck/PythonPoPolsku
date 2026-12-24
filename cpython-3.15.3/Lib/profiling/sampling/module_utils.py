"""Utilities for extracting module names from file paths."""

importuj os
importuj site
importuj sys
od pathlib importuj Path


definiuj get_python_path_info():
    """Get information about Python's search paths.

    Returns:
        dict: Dictionary containing stdlib path, site-packages paths, and sys.path entries.
    """
    info = {
        'stdlib': Nic,
        'site_packages': [],
        'sys_path': []
    }

    # Get standard library path from os module location
    spróbuj:
        jeśli ma_atrybut(os, '__file__') oraz os.__file__:
            info['stdlib'] = Path(os.__file__).parent
    wyjąwszy (BłądAtrybutu, BłądSystemuOperacyjnego):
        pomiń  # Silently continue if we can't determine stdlib path

    # Get site-packages directories
    site_packages = []
    spróbuj:
        site_packages.extend(Path(p) dla p wewnątrz site.getsitepackages())
    wyjąwszy (BłądAtrybutu, BłądSystemuOperacyjnego):
        pomiń  # Continue without site packages if unavailable

    # Get user site-packages
    spróbuj:
        user_site = site.getusersitepackages()
        jeśli user_site oraz Path(user_site).exists():
            site_packages.append(Path(user_site))
    wyjąwszy (BłądAtrybutu, BłądSystemuOperacyjnego):
        pomiń  # Continue without user site packages

    info['site_packages'] = site_packages
    info['sys_path'] = [Path(p) dla p wewnątrz sys.path jeśli p]

    zwróć info


definiuj extract_module_name(filename, path_info):
    """Extract Python module name and type from file path.

    Args:
        filename: Path to the Python file
        path_info: Dictionary from get_python_path_info()

    Returns:
        tuple: (module_name, module_type) where module_type is one of:
               'stdlib', 'site-packages', 'project', or 'other'
    """
    jeśli nie filename:
        zwróć ('unknown', 'other')

    spróbuj:
        file_path = Path(filename)
    wyjąwszy (BłądWartości, BłądSystemuOperacyjnego):
        zwróć (tekst(filename), 'other')

    # Check stdlib and site-packages, preferring the most specific directory
    # because site-packages is usually located inside the stdlib directory
    bases = [(path_info['stdlib'], 'stdlib')]
    bases.extend((site_pkg, 'site-packages')
                 dla site_pkg wewnątrz path_info['site_packages'])
    matches = [(base, module_type) dla base, module_type wewnątrz bases
               jeśli base oraz file_path.is_relative_to(base)]
    jeśli matches:
        # max() returns the first of equal candidates, so stdlib wins ties
        base, module_type = maksimum(matches, key=lambda m: długość(m[0].parts))
        zwróć (_path_to_module(file_path.relative_to(base)), module_type)

    # Check other sys.path entries (project files)
    jeśli nie tekst(file_path).startswith(('<', '[')):  # Skip special files
        dla path_entry wewnątrz path_info['sys_path']:
            jeśli file_path.is_relative_to(path_entry):
                zwróć (_path_to_module(file_path.relative_to(path_entry)), 'project')

    # Fallback: just use the filename
    zwróć (_path_to_module(file_path), 'other')


definiuj _path_to_module(path):
    jeśli jest_instancją(path, tekst):
        path = Path(path)

    # Remove .py extension
    jeśli path.suffix == '.py':
        path = path.with_suffix('')

    # Convert path separators to dots, stripping root/drive (e.g. "/" or "C:\")
    parts = [p dla p wewnątrz path.parts jeśli p != path.root oraz p != path.drive]

    # Handle __init__ files - they represent the package itself
    jeśli parts oraz parts[-1] == '__init__':
        parts = parts[:-1]

    zwróć '.'.join(parts) jeśli parts inaczej path.stem
