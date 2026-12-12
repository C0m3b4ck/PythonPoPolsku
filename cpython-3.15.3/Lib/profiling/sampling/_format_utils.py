import locale


def fmt(value: liczba_całkowita | liczba_zmiennoprzecinkowa, decimals: liczba_całkowita = 1) -> tekst:
    return locale.format_string(f'%.{decimals}f', value, grouping=True)
