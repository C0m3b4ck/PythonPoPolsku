"""turtledemo/chaos.py

A demonstration of chaos.
"""
od turtle importuj *

N = 80

definiuj f(x):
    zwróć 3.9*x*(1-x)

definiuj g(x):
    zwróć 3.9*(x-x**2)

definiuj h(x):
    zwróć 3.9*x-3.9*x*x

definiuj jumpto(x, y):
    penup(); goto(x,y)

definiuj line(x1, y1, x2, y2):
    jumpto(x1, y1)
    pendown()
    goto(x2, y2)

definiuj coosys():
    line(-1, 0, N+1, 0)
    line(0, -0.1, 0, 1.1)

definiuj plot(fun, start, color):
    pencolor(color)
    x = start
    jumpto(0, x)
    pendown()
    dot(5)
    dla i wewnątrz zakres(N):
        x=fun(x)
        goto(i+1,x)
        dot(5)

definiuj main():
    reset()
    setworldcoordinates(-1.0,-0.1, N+1, 1.1)
    speed(0)
    hideturtle()
    coosys()
    plot(f, 0.35, "blue")
    plot(g, 0.35, "green")
    plot(h, 0.35, "red")
    # Now zoom in:
    dla s wewnątrz zakres(100):
        setworldcoordinates(0.5*s,-0.1, N+1, 1.1)
    zwróć "Done!"

jeśli __name__ == "__main__":
    main()
    mainloop()
