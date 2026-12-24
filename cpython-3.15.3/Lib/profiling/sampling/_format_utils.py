importuj locale


definiuj fmt(value: liczba_całkowita | liczba_zmiennoprzecinkowa, decimals: liczba_całkowita = 1) -> tekst:
    zwróć locale.format_string(f'%.{decimals}f', value, grouping=Prawda)
