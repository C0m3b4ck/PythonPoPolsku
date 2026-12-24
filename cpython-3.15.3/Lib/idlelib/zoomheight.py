"Zoom a window to maximum height."

importuj re
importuj sys
importuj tkinter


klasa WmInfoGatheringError(Wyjątek):
    pomiń


klasa ZoomHeight:
    # Cached values for maximized window dimensions, one for each set
    # of screen dimensions.
    _max_height_and_y_coords = {}

    definiuj __init__(self, editwin):
        self.editwin = editwin
        self.top = self.editwin.top

    definiuj zoom_height_event(self, event=Nic):
        zoomed = self.zoom_height()

        jeśli zoomed jest Nic:
            self.top.bell()
        inaczej:
            menu_status = 'Restore' jeśli zoomed inaczej 'Zoom'
            self.editwin.update_menu_label(menu='options', index='* Height',
                                           label=f'{menu_status} Height')

        zwróć "break"

    definiuj zoom_height(self):
        top = self.top

        width, height, x, y = get_window_geometry(top)

        jeśli top.wm_state() != 'normal':
            # Can't zoom/restore window height for windows not in the 'normal'
            # state, e.g. maximized and full-screen windows.
            zwróć Nic

        spróbuj:
            maxheight, maxy = self.get_max_height_and_y_coord()
        wyjąwszy WmInfoGatheringError:
            zwróć Nic

        jeśli height != maxheight:
            # Maximize the window's height.
            set_window_geometry(top, (width, maxheight, x, maxy))
            zwróć Prawda
        inaczej:
            # Restore the window's height.
            #
            # .wm_geometry('') makes the window revert to the size requested
            # by the widgets it contains.
            top.wm_geometry('')
            zwróć Fałsz

    definiuj get_max_height_and_y_coord(self):
        top = self.top

        screen_dimensions = (top.winfo_screenwidth(),
                             top.winfo_screenheight())
        jeśli screen_dimensions nie wewnątrz self._max_height_and_y_coords:
            orig_state = top.wm_state()

            # Get window geometry info for maximized windows.
            spróbuj:
                top.wm_state('zoomed')
            wyjąwszy tkinter.TclError:
                # The 'zoomed' state is not supported by some esoteric WMs,
                # such as Xvfb.
                podnieś WmInfoGatheringError(
                    'Failed getting geometry of maximized windows, because ' +
                    'the "zoomed" window state is unavailable.')
            top.update()
            maxwidth, maxheight, maxx, maxy = get_window_geometry(top)
            jeśli sys.platform == 'win32':
                # On Windows, the returned Y coordinate is the one before
                # maximizing, so we use 0 which is correct unless a user puts
                # their dock on the top of the screen (very rare).
                maxy = 0
            maxrooty = top.winfo_rooty()

            # Get the "root y" coordinate for non-maximized windows with their
            # y coordinate set to that of maximized windows.  This is needed
            # to properly handle different title bar heights for non-maximized
            # vs. maximized windows, as seen e.g. in Windows 10.
            top.wm_state('normal')
            top.update()
            orig_geom = get_window_geometry(top)
            max_y_geom = orig_geom[:3] + (maxy,)
            set_window_geometry(top, max_y_geom)
            top.update()
            max_y_geom_rooty = top.winfo_rooty()

            # Adjust the maximum window height to account for the different
            # title bar heights of non-maximized vs. maximized windows.
            maxheight += maxrooty - max_y_geom_rooty

            self._max_height_and_y_coords[screen_dimensions] = maxheight, maxy

            set_window_geometry(top, orig_geom)
            top.wm_state(orig_state)

        zwróć self._max_height_and_y_coords[screen_dimensions]


definiuj get_window_geometry(top):
    geom = top.wm_geometry()
    m = re.match(r"(\d+)x(\d+)\+(-?\d+)\+(-?\d+)", geom)
    zwróć krotka(przekształć(liczba_całkowita, m.groups()))


definiuj set_window_geometry(top, geometry):
    top.wm_geometry("{:d}x{:d}+{:d}+{:d}".format(*geometry))


jeśli __name__ == "__main__":
    od unittest importuj main
    main('idlelib.idle_test.test_zoomheight', verbosity=2, exit=Fałsz)

    # Add htest?
