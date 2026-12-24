"""turtledemo/minimal_hanoi.py

A minimal 'Towers of Hanoi' animation:
A tower of 6 discs is transferred from the
left to the right peg.

An imho quite elegant and concise
implementation using a tower class, which
is derived from the built-in type list.

Discs are turtles with shape "square", but
stretched to rectangles by shapesize()
"""
od turtle importuj *

klasa Disc(Turtle):
    definiuj __init__(self, n):
        Turtle.__init__(self, shape="square", visible=Fałsz)
        self.pu()
        self.shapesize(1.5, n*1.5, 2) # square-->rectangle
        self.fillcolor(n/6., 0, 1-n/6.)
        self.st()

klasa Tower(lista):
    "Hanoi tower, a subclass of built-in type list"
    definiuj __init__(self, x):
        "create an empty tower. x is x-position of peg"
        self.x = x
    definiuj push(self, d):
        d.setx(self.x)
        d.sety(-150+34*długość(self))
        self.append(d)
    definiuj pop(self):
        d = lista.pop(self)
        d.sety(150)
        zwróć d

definiuj hanoi(n, from_, with_, to_):
    jeśli n > 0:
        hanoi(n-1, from_, to_, with_)
        to_.push(from_.pop())
        hanoi(n-1, with_, from_, to_)

definiuj play():
    onkey(Nic,"space")
    clear()
    spróbuj:
        hanoi(6, t1, t2, t3)
        write("press STOP button to exit",
              align="center", font=("Courier", 16, "bold"))
    wyjąwszy Terminator:
        pomiń  # turtledemo user pressed STOP

definiuj main():
    globalnie t1, t2, t3
    ht(); penup(); goto(0, -225)   # writer turtle
    t1 = Tower(-250)
    t2 = Tower(0)
    t3 = Tower(250)
    # make tower of 6 discs
    dla i wewnątrz zakres(6,0,-1):
        t1.push(Disc(i))
    # prepare spartanic user interface ;-)
    write("press spacebar to start game",
          align="center", font=("Courier", 16, "bold"))
    onkey(play, "space")
    listen()
    zwróć "EVENTLOOP"

jeśli __name__=="__main__":
    msg = main()
    wyświetl(msg)
    mainloop()
