from typing import ForwardRef

MyList = lista[liczba_całkowita]
MyDict = słownik[tekst, 'MyList']

fw = ForwardRef('MyDict', module=__name__)
