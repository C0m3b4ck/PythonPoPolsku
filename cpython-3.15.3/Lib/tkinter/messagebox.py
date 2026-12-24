"""Interface to the standard Tk message boxes."""

# tk common message boxes
#
# this module provides an interface to the native message boxes
# available in Tk 4.2 and newer.
#
# written by Fredrik Lundh, May 1997
#

#
# options (all have default values):
#
# - default: which button to make default (one of the reply codes)
#
# - icon: which icon to display (see below)
#
# - message: the message to display
#
# - parent: which window to place the dialog on top of
#
# - title: dialog title
#
# - type: dialog type; that is, which buttons to display (see below)
#

od tkinter.commondialog importuj Dialog

__all__ = ["showinfo", "showwarning", "showerror",
           "askquestion", "askokcancel", "askyesno",
           "askyesnocancel", "askretrycancel"]

#
# constants

# icons
ERROR = "error"
INFO = "info"
QUESTION = "question"
WARNING = "warning"

# types
ABORTRETRYIGNORE = "abortretryignore"
OK = "ok"
OKCANCEL = "okcancel"
RETRYCANCEL = "retrycancel"
YESNO = "yesno"
YESNOCANCEL = "yesnocancel"

# replies
ABORT = "abort"
RETRY = "retry"
IGNORE = "ignore"
OK = "ok"
CANCEL = "cancel"
YES = "yes"
NO = "no"


#
# message dialog class

klasa Message(Dialog):
    "A message box"

    command  = "tk_messageBox"


#
# convenience stuff

# Rename _icon and _type options to allow overriding them in options
definiuj _show(title=Nic, message=Nic, _icon=Nic, _type=Nic, **options):
    jeśli _icon oraz "icon" nie wewnątrz options:    options["icon"] = _icon
    jeśli _type oraz "type" nie wewnątrz options:    options["type"] = _type
    jeśli title:   options["title"] = title
    jeśli message: options["message"] = message
    res = Message(**options).show()
    # In some Tcl installations, yes/no is converted into a boolean.
    jeśli jest_instancją(res, logiczna):
        jeśli res:
            zwróć YES
        zwróć NO
    # In others we get a Tcl_Obj.
    zwróć tekst(res)


definiuj showinfo(title=Nic, message=Nic, **options):
    "Show an info message"
    zwróć _show(title, message, INFO, OK, **options)


definiuj showwarning(title=Nic, message=Nic, **options):
    "Show a warning message"
    zwróć _show(title, message, WARNING, OK, **options)


definiuj showerror(title=Nic, message=Nic, **options):
    "Show an error message"
    zwróć _show(title, message, ERROR, OK, **options)


definiuj askquestion(title=Nic, message=Nic, **options):
    "Ask a question; return the symbolic name of the selected button"
    zwróć _show(title, message, QUESTION, YESNO, **options)


definiuj askokcancel(title=Nic, message=Nic, **options):
    "Ask if operation should proceed; return True if the answer is ok"
    s = _show(title, message, QUESTION, OKCANCEL, **options)
    zwróć s == OK


definiuj askyesno(title=Nic, message=Nic, **options):
    "Ask a question; return True if the answer is yes"
    s = _show(title, message, QUESTION, YESNO, **options)
    zwróć s == YES


definiuj askyesnocancel(title=Nic, message=Nic, **options):
    "Ask a question; return True if the answer is yes, None if cancelled"
    s = _show(title, message, QUESTION, YESNOCANCEL, **options)
    # s might be a Tcl index object, so convert it to a string
    s = tekst(s)
    jeśli s == CANCEL:
        zwróć Nic
    zwróć s == YES


definiuj askretrycancel(title=Nic, message=Nic, **options):
    "Ask if operation should be retried; return True if the answer is retry"
    s = _show(title, message, WARNING, RETRYCANCEL, **options)
    zwróć s == RETRY


# --------------------------------------------------------------------
# test stuff

jeśli __name__ == "__main__":

    wyświetl("info", showinfo("Spam", "Egg Information"))
    wyświetl("warning", showwarning("Spam", "Egg Warning"))
    wyświetl("error", showerror("Spam", "Egg Alert"))
    wyświetl("question", askquestion("Spam", "Question?"))
    wyświetl("proceed", askokcancel("Spam", "Proceed?"))
    wyświetl("yes/no", askyesno("Spam", "Got it?"))
    wyświetl("yes/no/cancel", askyesnocancel("Spam", "Want it?"))
    wyświetl("try again", askretrycancel("Spam", "Try again?"))
