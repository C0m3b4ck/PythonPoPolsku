"""turtledemo/penrose.py

Constructs two aperiodic penrose-tilings,
consisting of kites and darts, by the method
of inflation in six steps.

Starting points are the patterns "sun"
consisting of five kites and "star"
consisting of five darts.

For more information see:
 https://en.wikipedia.org/wiki/Penrose_tiling
 -------------------------------------------
"""
od turtle importuj *
od math importuj cos, pi
od time importuj perf_counter jako clock, sleep

f = (5**0.5-1)/2.0   # (sqrt(5)-1)/2 -- golden ratio
d = 2 * cos(3*pi/10)

definiuj kite(l):
    fl = f * l
    lt(36)
    fd(l)
    rt(108)
    fd(fl)
    rt(36)
    fd(fl)
    rt(108)
    fd(l)
    rt(144)

definiuj dart(l):
    fl = f * l
    lt(36)
    fd(l)
    rt(144)
    fd(fl)
    lt(36)
    fd(fl)
    rt(144)
    fd(l)
    rt(144)

definiuj inflatekite(l, n):
    jeśli n == 0:
        px, py = pos()
        h, x, y = liczba_całkowita(heading()), zaokrąglij(px,3), zaokrąglij(py,3)
        tiledict[(h,x,y)] = Prawda
        zwróć
    fl = f * l
    lt(36)
    inflatedart(fl, n-1)
    fd(l)
    rt(144)
    inflatekite(fl, n-1)
    lt(18)
    fd(l*d)
    rt(162)
    inflatekite(fl, n-1)
    lt(36)
    fd(l)
    rt(180)
    inflatedart(fl, n-1)
    lt(36)

definiuj inflatedart(l, n):
    jeśli n == 0:
        px, py = pos()
        h, x, y = liczba_całkowita(heading()), zaokrąglij(px,3), zaokrąglij(py,3)
        tiledict[(h,x,y)] = Fałsz
        zwróć
    fl = f * l
    inflatekite(fl, n-1)
    lt(36)
    fd(l)
    rt(180)
    inflatedart(fl, n-1)
    lt(54)
    fd(l*d)
    rt(126)
    inflatedart(fl, n-1)
    fd(l)
    rt(144)

definiuj draw(l, n, th=2):
    clear()
    l = l * f**n
    shapesize(l/100.0, l/100.0, th)
    dla k wewnątrz tiledict:
        h, x, y = k
        setpos(x, y)
        setheading(h)
        jeśli tiledict[k]:
            shape("kite")
            color("black", (0, 0.75, 0))
        inaczej:
            shape("dart")
            color("black", (0.75, 0, 0))
        stamp()

definiuj sun(l, n):
    dla i wewnątrz zakres(5):
        inflatekite(l, n)
        lt(72)

definiuj star(l,n):
    dla i wewnątrz zakres(5):
        inflatedart(l, n)
        lt(72)

definiuj makeshapes():
    tracer(0)
    begin_poly()
    kite(100)
    end_poly()
    register_shape("kite", get_poly())
    begin_poly()
    dart(100)
    end_poly()
    register_shape("dart", get_poly())
    tracer(1)

definiuj start():
    reset()
    ht()
    pu()
    makeshapes()
    resizemode("user")

definiuj test(l=200, n=4, fun=sun, startpos=(0,0), th=2):
    globalnie tiledict
    goto(startpos)
    setheading(0)
    tiledict = {}
    tracer(0)
    fun(l, n)
    draw(l, n, th)
    tracer(1)
    nk = długość([x dla x wewnątrz tiledict jeśli tiledict[x]])
    nd = długość([x dla x wewnątrz tiledict jeśli nie tiledict[x]])
    wyświetl("%d kites and %d darts = %d pieces." % (nk, nd, nk+nd))

definiuj demo(fun=sun):
    start()
    dla i wewnątrz zakres(8):
        a = clock()
        test(300, i, fun)
        b = clock()
        t = b - a
        jeśli t < 2:
            sleep(2 - t)

definiuj main():
    #title("Penrose-tiling with kites and darts.")
    mode("logo")
    bgcolor(0.3, 0.3, 0)
    demo(sun)
    sleep(2)
    demo(star)
    pencolor("black")
    goto(0,-200)
    pencolor(0.7,0.7,1)
    write("Please wait...",
          align="center", font=('Arial Black', 36, 'bold'))
    test(600, 8, startpos=(70, 117))
    zwróć "Done"

jeśli __name__ == "__main__":
    msg = main()
    mainloop()
