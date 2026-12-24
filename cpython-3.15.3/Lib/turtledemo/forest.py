"""turtledemo/forest.py

Displays a 'forest' of 3 breadth-first trees,
similar to the one in tree.py.
For further details, see tree.py.

This example is a breadth-first rewrite of
a Logo program by Erich Neuwirth.
"""
od turtle importuj Turtle, colormode, tracer, mainloop
od random importuj randrange
od time importuj perf_counter jako clock

definiuj symRandom(n):
    zwróć randrange(-n,n+1)

definiuj randomize( branchlist, angledist, sizedist ):
    zwróć [ (angle+symRandom(angledist),
              sizefactor*1.01**symRandom(sizedist))
                     dla angle, sizefactor wewnątrz branchlist ]

definiuj randomfd( t, distance, parts, angledist ):
    dla i wewnątrz zakres(parts):
        t.left(symRandom(angledist))
        t.forward( (1.0 * distance)/parts )

definiuj tree(tlist, size, level, widthfactor, branchlists, angledist=10, sizedist=5):
    # benutzt Liste von turtles und Liste von Zweiglisten,
    # fuer jede turtle eine!
    jeśli level > 0:
        lst = []
        brs = []
        dla t, branchlist wewnątrz lista(spakuj(tlist,branchlists)):
            t.pensize( size * widthfactor )
            t.pencolor( 255 - (180 - 11 * level + symRandom(15)),
                        180 - 11 * level + symRandom(15),
                        0 )
            t.pendown()
            randomfd(t, size, level, angledist )
            wydaj 1
            dla angle, sizefactor wewnątrz branchlist:
                t.left(angle)
                lst.append(t.clone())
                brs.append(randomize(branchlist, angledist, sizedist))
                t.right(angle)
        dla x wewnątrz tree(lst, size*sizefactor, level-1, widthfactor, brs,
                      angledist, sizedist):
            wydaj Nic


definiuj start(t,x,y):
    colormode(255)
    t.reset()
    t.speed(0)
    t.hideturtle()
    t.left(90)
    t.penup()
    t.setpos(x,y)
    t.pendown()

definiuj doit1(level, pen):
    pen.hideturtle()
    start(pen, 20, -208)
    t = tree( [pen], 80, level, 0.1, [[ (45,0.69), (0,0.65), (-45,0.71) ]] )
    zwróć t

definiuj doit2(level, pen):
    pen.hideturtle()
    start(pen, -135, -130)
    t = tree( [pen], 120, level, 0.1, [[ (45,0.69), (-45,0.71) ]] )
    zwróć t

definiuj doit3(level, pen):
    pen.hideturtle()
    start(pen, 190, -90)
    t = tree( [pen], 100, level, 0.1, [[ (45,0.7), (0,0.72), (-45,0.65) ]] )
    zwróć t

# Hier 3 Baumgeneratoren:
definiuj main():
    p = Turtle()
    p.ht()
    tracer(75,0)
    u = doit1(6, Turtle(undobuffersize=1))
    s = doit2(7, Turtle(undobuffersize=1))
    t = doit3(5, Turtle(undobuffersize=1))
    a = clock()
    dopóki Prawda:
        done = 0
        dla b wewnątrz u,s,t:
            spróbuj:
                b.__next__()
            wyjąwszy:
                done += 1
        jeśli done == 3:
            przerwij

    tracer(1,10)
    b = clock()
    zwróć "runtime: %.2f sec." % (b-a)

jeśli __name__ == '__main__':
    main()
    mainloop()
