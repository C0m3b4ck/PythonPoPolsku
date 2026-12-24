"""turtledemo/paint.py

A simple  event-driven paint program.
- Left mouse button moves turtle.
- Middle mouse button changes color.
- Right mouse button toggles between pen up
(no line drawn when the turtle moves) and
pen down (line is drawn). If pen up follows
at least two pen-down moves, the polygon that
includes the starting point is filled.
 -------------------------------------------
 Play around by clicking into the canvas
 using all three mouse buttons.
 -------------------------------------------
"""
od turtle importuj *

definiuj switchupdown(x=0, y=0):
    jeśli pen()["pendown"]:
        end_fill()
        up()
    inaczej:
        down()
        begin_fill()

definiuj changecolor(x=0, y=0):
    globalnie colors
    colors = colors[1:]+colors[:1]
    color(colors[0])

definiuj main():
    globalnie colors
    shape("circle")
    resizemode("user")
    shapesize(.5)
    width(3)
    colors=["red", "green", "blue", "yellow"]
    color(colors[0])
    switchupdown()
    onscreenclick(goto,1)
    onscreenclick(changecolor,2)
    onscreenclick(switchupdown,3)
    zwróć "EVENTLOOP"

jeśli __name__ == "__main__":
    msg = main()
    wyświetl(msg)
    mainloop()
