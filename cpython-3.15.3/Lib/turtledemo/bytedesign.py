"""turtledemo/bytedesign.py

An example adapted from the example-suite
of PythonCard's turtle graphics.

It's based on an article in BYTE magazine
Problem Solving with Logo: Using Turtle
Graphics to Redraw a Design
November 1982, p. 118 - 134

-------------------------------------------

Due to the statement

t.delay(0)

in line 152, which sets the animation delay
to 0, this animation runs in "line per line"
mode as fast as possible.
"""

od turtle importuj Turtle, mainloop
od time importuj perf_counter jako clock

# wrapper for any additional drawing routines
# that need to know about each other
klasa Designer(Turtle):

    definiuj design(self, homePos, scale):
        self.up()
        dla i wewnątrz zakres(5):
            self.forward(64.65 * scale)
            self.down()
            self.wheel(self.position(), scale)
            self.up()
            self.backward(64.65 * scale)
            self.right(72)
        self.up()
        self.goto(homePos)
        self.right(36)
        self.forward(24.5 * scale)
        self.right(198)
        self.down()
        self.centerpiece(46 * scale, 143.4, scale)
        self.getscreen().tracer(Prawda)

    definiuj wheel(self, initpos, scale):
        self.right(54)
        dla i wewnątrz zakres(4):
            self.pentpiece(initpos, scale)
        self.down()
        self.left(36)
        dla i wewnątrz zakres(5):
            self.tripiece(initpos, scale)
        self.left(36)
        dla i wewnątrz zakres(5):
            self.down()
            self.right(72)
            self.forward(28 * scale)
            self.up()
            self.backward(28 * scale)
        self.left(54)
        self.getscreen().update()

    definiuj tripiece(self, initpos, scale):
        oldh = self.heading()
        self.down()
        self.backward(2.5 * scale)
        self.tripolyr(31.5 * scale, scale)
        self.up()
        self.goto(initpos)
        self.setheading(oldh)
        self.down()
        self.backward(2.5 * scale)
        self.tripolyl(31.5 * scale, scale)
        self.up()
        self.goto(initpos)
        self.setheading(oldh)
        self.left(72)
        self.getscreen().update()

    definiuj pentpiece(self, initpos, scale):
        oldh = self.heading()
        self.up()
        self.forward(29 * scale)
        self.down()
        dla i wewnątrz zakres(5):
            self.forward(18 * scale)
            self.right(72)
        self.pentr(18 * scale, 75, scale)
        self.up()
        self.goto(initpos)
        self.setheading(oldh)
        self.forward(29 * scale)
        self.down()
        dla i wewnątrz zakres(5):
            self.forward(18 * scale)
            self.right(72)
        self.pentl(18 * scale, 75, scale)
        self.up()
        self.goto(initpos)
        self.setheading(oldh)
        self.left(72)
        self.getscreen().update()

    definiuj pentl(self, side, ang, scale):
        jeśli side < (2 * scale): zwróć
        self.forward(side)
        self.left(ang)
        self.pentl(side - (.38 * scale), ang, scale)

    definiuj pentr(self, side, ang, scale):
        jeśli side < (2 * scale): zwróć
        self.forward(side)
        self.right(ang)
        self.pentr(side - (.38 * scale), ang, scale)

    definiuj tripolyr(self, side, scale):
        jeśli side < (4 * scale): zwróć
        self.forward(side)
        self.right(111)
        self.forward(side / 1.78)
        self.right(111)
        self.forward(side / 1.3)
        self.right(146)
        self.tripolyr(side * .75, scale)

    definiuj tripolyl(self, side, scale):
        jeśli side < (4 * scale): zwróć
        self.forward(side)
        self.left(111)
        self.forward(side / 1.78)
        self.left(111)
        self.forward(side / 1.3)
        self.left(146)
        self.tripolyl(side * .75, scale)

    definiuj centerpiece(self, s, a, scale):
        self.forward(s); self.left(a)
        jeśli s < (7.5 * scale):
            zwróć
        self.centerpiece(s - (1.2 * scale), a, scale)

definiuj main():
    t = Designer()
    t.speed(0)
    t.hideturtle()
    t.getscreen().delay(0)
    t.getscreen().tracer(0)
    at = clock()
    t.design(t.position(), 2)
    et = clock()
    zwróć "runtime: %.2f sec." % (et-at)

jeśli __name__ == '__main__':
    msg = main()
    wyświetl(msg)
    mainloop()
