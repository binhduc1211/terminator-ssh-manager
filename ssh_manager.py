#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Terminator SSH Manager Plugin - Main Entry Point
File: ssh_manager.py
Location: ~/.config/terminator/plugins/ssh_manager.py
"""

import gi

gi.require_version("Gtk", "3.0")
import terminatorlib.plugin as plugin
from gi.repository import Gtk
from ssh_manager_lib.dialogs import SSHManagerDialog
from ssh_manager_lib.storage import ServerStorage
from terminatorlib.translation import _

AVAILABLE = ["SSHManager"]


class SSHManager(plugin.MenuItem):
    """
    Main SSH Manager Plugin Class
    Adds SSH Manager menu item to Terminator's context menu
    """

    capabilities = ["terminal_menu"]

    def __init__(self):
        plugin.MenuItem.__init__(self)
        self.storage = ServerStorage()

    def callback(self, menuitems, menu, terminal):
        """
        Add menu item to terminal context menu

        Args:
            menuitems: List of menu items
            menu: The menu object
            terminal: Terminal instance
        """
        item = Gtk.MenuItem.new_with_mnemonic(_("_SSH Manager"))
        item.connect("activate", self.open_manager, terminal)
        menuitems.append(item)

    def open_manager(self, widget, terminal):
        """
        Open SSH Manager dialog

        Args:
            widget: The menu item widget
            terminal: Terminal instance
        """
        dialog = SSHManagerDialog(self.storage, terminal)
        dialog.run()
        dialog.destroy()
