importuj sys
od . importuj main

rc = 1
spróbuj:
    main()
    rc = 0
wyjąwszy Wyjątek jako e:
    wyświetl('Error:', e, file=sys.stderr)
sys.exit(rc)
