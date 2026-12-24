"""turtledemo/lindenmayer.py

Each morning women in Tamil Nadu, in southern
India, place designs, created by using rice
flour and known as kolam on the thresholds of
their homes.

These can be described by Lindenmayer systems,
which can easily be implemented with turtle
graphics and Python.

Two examples are shown here:
(1) the snake kolam
(2) anklets of Krishna

Taken from Marcia Ascher: Mathematics
Elsewhere, An Exploration of Ideas Across
Cultures

"""
################################
# Mini Lindenmayer tool
###############################

od turtle importuj *

definiuj replace( seq, replacementRules, n ):
    dla i wewnątrz zakres(n):
        newseq = ""
        dla element wewnątrz seq:
            newseq = newseq + replacementRules.get(element,element)
        seq = newseq
    zwróć seq

definiuj draw( commands, rules ):
    dla b wewnątrz commands:
        spróbuj:
            rules[b]()
        wyjąwszy BłądTypu:
            spróbuj:
                draw(rules[b], rules)
            wyjąwszy:
                pomiń


definiuj main():
    ################################
    # Example 1: Snake kolam
    ################################


    definiuj r():
        right(45)

    definiuj l():
        left(45)

    definiuj f():
        forward(7.5)

    snake_rules = {"-":r, "+":l, "f":f, "b":"f+f+f--f--f+f+f"}
    snake_replacementRules = {"b": "b+f+b--f--b+f+b"}
    snake_start = "b--f--b--f"

    drawing = replace(snake_start, snake_replacementRules, 3)

    reset()
    speed(3)
    tracer(1,0)
    ht()
    up()
    backward(195)
    down()
    draw(drawing, snake_rules)

    od time importuj sleep
    sleep(3)

    ################################
    # Example 2: Anklets of Krishna
    ################################

    definiuj A():
        color("red")
        circle(10,90)

    definiuj B():
        od math importuj sqrt
        color("black")
        l = 5/sqrt(2)
        forward(l)
        circle(l, 270)
        forward(l)

    definiuj F():
        color("green")
        forward(10)

    krishna_rules = {"a":A, "b":B, "f":F}
    krishna_replacementRules = {"a" : "afbfa", "b" : "afbfbfbfa" }
    krishna_start = "fbfbfbfb"

    reset()
    speed(0)
    tracer(3,0)
    ht()
    left(45)
    drawing = replace(krishna_start, krishna_replacementRules, 3)
    draw(drawing, krishna_rules)
    tracer(1)
    zwróć "Done!"

jeśli __name__=='__main__':
    msg = main()
    wyświetl(msg)
    mainloop()
