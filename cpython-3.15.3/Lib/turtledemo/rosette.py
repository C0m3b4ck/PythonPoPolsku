"""turtledemo/rosette.py

This example is
inspired by the Wikipedia article on turtle
graphics. (See example wikipedia1 for URLs)

First we create (ne-1) (i.e. 35 in this
example) copies of our first turtle p.
Then we let them perform their steps in
parallel.

Followed by a complete undo().
"""
od turtle importuj Screen, Turtle, mainloop
od time importuj perf_counter jako clock, sleep

definiuj mn_eck(p, ne,sz):
    turtlelist = [p]
    #create ne-1 additional turtles
    dla i wewnątrz zakres(1,ne):
        q = p.clone()
        q.rt(360.0/ne)
        turtlelist.append(q)
        p = q
    dla i wewnątrz zakres(ne):
        c = bezwzględna(ne/2.0-i)/(ne*.7)
        # let those ne turtles make a step
        # in parallel:
        dla t wewnątrz turtlelist:
            t.rt(360./ne)
            t.pencolor(1-c,0,c)
            t.fd(sz)

definiuj main():
    s = Screen()
    s.bgcolor("black")
    p=Turtle()
    p.speed(0)
    p.hideturtle()
    p.pencolor("red")
    p.pensize(3)

    s.tracer(36,0)

    at = clock()
    mn_eck(p, 36, 19)
    et = clock()
    z1 = et-at

    sleep(1)

    at = clock()
    dopóki którakolwiek(t.undobufferentries() dla t wewnątrz s.turtles()):
        dla t wewnątrz s.turtles():
            t.undo()
    et = clock()
    zwróć "runtime: %.3f sec" % (z1+et-at)


jeśli __name__ == '__main__':
    msg = main()
    wyświetl(msg)
    mainloop()
