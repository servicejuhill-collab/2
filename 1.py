#!/usr/bin/env python3
import os
import shutil
import curses

def list_usb_sticks():
    """Liste alle USB-Sticks (keine SD-Karten) unter /dev/disk/by-id/"""
    usb_devices = []
    path = "/dev/disk/by-id/"
    if os.path.exists(path):
        for dev in os.listdir(path):
            if "usb" in dev.lower():
                real_path = os.path.realpath(os.path.join(path, dev))
                usb_devices.append(real_path)
    return list(set(usb_devices))  # Duplikate entfernen

def file_explorer(stdscr, start_path):
    curses.curs_set(0)
    current_path = os.path.abspath(start_path)

    while True:
        stdscr.clear()
        stdscr.addstr(0, 0, f"Pfad: {current_path}\n", curses.A_BOLD)
        try:
            entries = os.listdir(current_path)
        except PermissionError:
            entries = []
        entries.sort()
        entries = ['..'] + entries  # .. für zurück
        pointer = 0

        while True:
            for i, entry in enumerate(entries):
                if i == pointer:
                    stdscr.addstr(i+1, 0, entry, curses.A_REVERSE)
                else:
                    stdscr.addstr(i+1, 0, entry)
            key = stdscr.getch()

            if key == curses.KEY_UP and pointer > 0:
                pointer -= 1
            elif key == curses.KEY_DOWN and pointer < len(entries) - 1:
                pointer += 1
            elif key == curses.KEY_ENTER or key in [10, 13]:
                selected = entries[pointer]
                if selected == '..':
                    current_path = os.path.dirname(current_path)
                else:
                    selected_path = os.path.join(current_path, selected)
                    if os.path.isdir(selected_path):
                        current_path = selected_path
                    else:
                        # Datei ausgewählt -> USB auswählen
                        usb_choice = usb_selector(stdscr)
                        if usb_choice:
                            copy_file_to_usb(selected_path, usb_choice)
                            stdscr.clear()
                            stdscr.addstr(0, 0, f"Datei {selected} kopiert nach {usb_choice}!")
                            stdscr.addstr(2, 0, "Drücke eine Taste, um fortzufahren...")
                            stdscr.getch()
                break
            stdscr.refresh()

def usb_selector(stdscr):
    usb_sticks = list_usb_sticks()
    if not usb_sticks:
        stdscr.clear()
        stdscr.addstr(0, 0, "Keine USB-Sticks gefunden! Drücke eine Taste...")
        stdscr.getch()
        return None

    pointer = 0
    while True:
        stdscr.clear()
        stdscr.addstr(0, 0, "Wähle einen USB-Stick:\n", curses.A_BOLD)
        for i, usb in enumerate(usb_sticks):
            if i == pointer:
                stdscr.addstr(i+1, 0, usb, curses.A_REVERSE)
            else:
                stdscr.addstr(i+1, 0, usb)
        key = stdscr.getch()
        if key == curses.KEY_UP and pointer > 0:
            pointer -= 1
        elif key == curses.KEY_DOWN and pointer < len(usb_sticks) - 1:
            pointer += 1
        elif key == curses.KEY_ENTER or key in [10, 13]:
            return usb_sticks[pointer]
        stdscr.refresh()

def copy_file_to_usb(file_path, usb_device):
    # Mount USB temporär in /mnt/usb
    mount_point = "/mnt/usb"
    os.makedirs(mount_point, exist_ok=True)
    os.system(f"sudo mount {usb_device} {mount_point}")
    shutil.copy(file_path, mount_point)
    os.system(f"sudo umount {mount_point}")

if __name__ == "__main__":
    curses.wrapper(file_explorer, os.path.expanduser("~"))
