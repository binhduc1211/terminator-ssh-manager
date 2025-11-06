#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GUI Dialogs for SSH Manager - Single Column Layout
"""

import gi

gi.require_version("Gtk", "3.0")
import os

from gi.repository import Gtk

from .ssh_connector import SSHConnector


class SSHManagerDialog(Gtk.Dialog):
    """Main SSH Manager Dialog Window"""

    def __init__(self, storage, terminal):
        super().__init__(
            title="SSH Manager", flags=Gtk.DialogFlags.MODAL, transient_for=None
        )

        self.storage = storage
        self.terminal = terminal
        self.set_default_size(600, 500)
        self.set_border_width(10)

        # Build UI
        self._build_ui()

        self.show_all()

    def _build_ui(self):
        """Build the main user interface"""
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.get_content_area().add(main_box)

        # Search bar
        search_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)

        self.search_entry = Gtk.SearchEntry()
        self.search_entry.set_placeholder_text("Filter by name or host...")
        self.search_entry.connect("search-changed", self._on_search_changed)
        search_box.pack_start(self.search_entry, True, True, 0)

        main_box.pack_start(search_box, False, False, 0)

        # Server list with scrolled window
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        scrolled.set_vexpand(True)

        self.listbox = Gtk.ListBox()
        self.listbox.set_selection_mode(Gtk.SelectionMode.NONE)
        scrolled.add(self.listbox)

        self._populate_server_list()

        main_box.pack_start(scrolled, True, True, 0)

        # Bottom action buttons
        button_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)

        add_btn = Gtk.Button(label="Add Server")
        add_btn.connect("clicked", self._add_server)
        button_box.pack_start(add_btn, False, False, 0)

        close_btn = Gtk.Button(label="Close")
        close_btn.connect("clicked", lambda w: self.destroy())
        button_box.pack_end(close_btn, False, False, 0)

        main_box.pack_start(button_box, False, False, 0)

    def _populate_server_list(self, filter_text=""):
        """Populate the server list"""
        # Clear existing items
        for child in self.listbox.get_children():
            self.listbox.remove(child)

        # Add servers
        servers = self.storage.search_servers(filter_text)

        if not servers:
            # Show empty state
            empty_label = Gtk.Label(
                label="No servers found. Click 'Add Server' to create one."
            )
            empty_label.set_opacity(0.5)
            empty_label.set_margin_top(50)
            empty_label.set_margin_bottom(50)
            self.listbox.add(empty_label)
        else:
            for server in servers:
                row = self._create_server_row(server)
                self.listbox.add(row)

        self.listbox.show_all()

    def _create_server_row(self, server):
        """Create a detailed row for a server"""
        row = Gtk.ListBoxRow()
        row.set_activatable(False)
        row.set_selectable(False)

        # Main container
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        main_box.set_margin_top(10)
        main_box.set_margin_bottom(10)
        main_box.set_margin_start(15)
        main_box.set_margin_end(15)

        # Top row: Name and actions
        top_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)

        # Server name (bold and larger)
        name_label = Gtk.Label()
        name_label.set_markup(
            f"<b><big>{server.get('name', 'Unnamed Server')}</big></b>"
        )
        name_label.set_halign(Gtk.Align.START)
        name_label.set_hexpand(True)
        top_box.pack_start(name_label, True, True, 0)

        # Action buttons
        action_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)

        connect_btn = Gtk.Button(label="Connect")
        connect_btn.get_style_context().add_class("suggested-action")
        connect_btn.connect("clicked", self._connect_to_server, server)
        action_box.pack_start(connect_btn, False, False, 0)

        edit_btn = Gtk.Button(label="Edit")
        edit_btn.connect("clicked", self._edit_server, server)
        action_box.pack_start(edit_btn, False, False, 0)

        delete_btn = Gtk.Button(label="Delete")
        delete_btn.get_style_context().add_class("destructive-action")
        delete_btn.connect("clicked", self._delete_server, server)
        action_box.pack_start(delete_btn, False, False, 0)

        top_box.pack_start(action_box, False, False, 0)

        main_box.pack_start(top_box, False, False, 0)

        # Info grid
        info_grid = Gtk.Grid()
        info_grid.set_column_spacing(15)
        info_grid.set_row_spacing(5)

        row_num = 0

        # Connection info
        self._add_info_row(
            info_grid,
            row_num,
            "Connection:",
            f"ssh -p {server.get('port', 22)} {server.get('user', 'root')}@{server.get('host', 'N/A')}",
        )
        row_num += 1

        # Auth type
        auth_type = server.get("auth_type", "key")
        if auth_type == "password":
            auth_display = "Password (••••••)"
        else:
            key_file = server.get("key_file", "")
            if key_file:
                auth_display = f"SSH Key: {key_file}"
            else:
                auth_display = "SSH Key (default)"

        self._add_info_row(info_grid, row_num, "Auth:", auth_display)
        row_num += 1

        # Description (if exists)
        description = server.get("description", "")
        if description:
            self._add_info_row(info_grid, row_num, "Description:", description)
            row_num += 1

        main_box.pack_start(info_grid, False, False, 0)

        # Separator
        separator = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
        main_box.pack_start(separator, False, False, 0)

        row.add(main_box)
        return row

    def _add_info_row(self, grid, row, label_text, value_text):
        """Add an info row to the grid"""
        label = Gtk.Label(label=label_text)
        label.set_halign(Gtk.Align.END)
        label.set_valign(Gtk.Align.START)
        label.get_style_context().add_class("dim-label")
        grid.attach(label, 0, row, 1, 1)

        value = Gtk.Label(label=value_text)
        value.set_halign(Gtk.Align.START)
        value.set_valign(Gtk.Align.START)
        value.set_selectable(True)
        value.set_line_wrap(True)
        value.set_max_width_chars(50)
        grid.attach(value, 1, row, 1, 1)

    def _on_search_changed(self, entry):
        """Handle search text change"""
        self._populate_server_list(entry.get_text())

    def _connect_to_server(self, widget, server):
        """Connect to the selected server"""
        self.destroy()
        SSHConnector.connect(self.terminal, server)

    def _add_server(self, widget):
        """Open dialog to add new server"""
        dialog = ServerEditDialog(self, None)
        response = dialog.run()

        if response == Gtk.ResponseType.OK:
            server = dialog.get_server_data()
            self.storage.add_server(server)
            self._populate_server_list()

        dialog.destroy()

    def _edit_server(self, widget, server):
        """Open dialog to edit server"""
        dialog = ServerEditDialog(self, server)
        response = dialog.run()

        if response == Gtk.ResponseType.OK:
            updated_server = dialog.get_server_data()
            self.storage.update_server(server, updated_server)
            self._populate_server_list()

        dialog.destroy()

    def _delete_server(self, widget, server):
        """Delete selected server"""
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text=f"Delete server '{server.get('name', '')}'?",
        )
        dialog.format_secondary_text("This action cannot be undone.")
        response = dialog.run()
        dialog.destroy()

        if response == Gtk.ResponseType.YES:
            self.storage.delete_server(server)
            self._populate_server_list()


class ServerEditDialog(Gtk.Dialog):
    """Dialog for adding/editing server configuration"""

    def __init__(self, parent, server=None):
        title = "Edit Server" if server else "Add New Server"
        super().__init__(title=title, transient_for=parent, flags=0)

        self.server = server or {}
        self.set_default_size(450, 400)
        self.set_border_width(10)

        self.add_buttons(
            Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL, Gtk.STOCK_OK, Gtk.ResponseType.OK
        )

        self._build_form()
        self.show_all()

        # Hide password or key file fields based on initial selection
        self._on_auth_changed(self.auth_combo)

    def _build_form(self):
        """Build the server configuration form"""
        box = self.get_content_area()
        grid = Gtk.Grid()
        grid.set_row_spacing(10)
        grid.set_column_spacing(10)
        box.add(grid)

        row = 0

        # Name
        grid.attach(Gtk.Label(label="Name:", halign=Gtk.Align.END), 0, row, 1, 1)
        self.name_entry = Gtk.Entry()
        self.name_entry.set_text(self.server.get("name", ""))
        self.name_entry.set_hexpand(True)
        grid.attach(self.name_entry, 1, row, 1, 1)
        row += 1

        # Host
        grid.attach(Gtk.Label(label="Host:", halign=Gtk.Align.END), 0, row, 1, 1)
        self.host_entry = Gtk.Entry()
        self.host_entry.set_text(self.server.get("host", ""))
        grid.attach(self.host_entry, 1, row, 1, 1)
        row += 1

        # Port
        grid.attach(Gtk.Label(label="Port:", halign=Gtk.Align.END), 0, row, 1, 1)
        self.port_entry = Gtk.Entry()
        self.port_entry.set_text(str(self.server.get("port", 22)))
        self.port_entry.set_width_chars(10)
        grid.attach(self.port_entry, 1, row, 1, 1)
        row += 1

        # User
        grid.attach(Gtk.Label(label="User:", halign=Gtk.Align.END), 0, row, 1, 1)
        self.user_entry = Gtk.Entry()
        self.user_entry.set_text(self.server.get("user", "root"))
        grid.attach(self.user_entry, 1, row, 1, 1)
        row += 1

        # Authentication Type
        grid.attach(Gtk.Label(label="Auth Type:", halign=Gtk.Align.END), 0, row, 1, 1)
        self.auth_combo = Gtk.ComboBoxText()
        self.auth_combo.append("key", "SSH Key")
        self.auth_combo.append("password", "Password")

        # Set active based on saved server
        auth_type = self.server.get("auth_type", "key")
        self.auth_combo.set_active_id(auth_type)

        self.auth_combo.connect("changed", self._on_auth_changed)
        grid.attach(self.auth_combo, 1, row, 1, 1)
        row += 1

        # SSH Key File (shown when auth_type is 'key')
        self.key_label = Gtk.Label(label="SSH Key:", halign=Gtk.Align.END)
        grid.attach(self.key_label, 0, row, 1, 1)

        key_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
        self.key_entry = Gtk.Entry()
        self.key_entry.set_text(self.server.get("key_file", ""))
        self.key_entry.set_placeholder_text("~/.ssh/id_rsa (leave empty for default)")
        key_box.pack_start(self.key_entry, True, True, 0)

        browse_btn = Gtk.Button(label="Browse...")
        browse_btn.connect("clicked", self._browse_key_file)
        key_box.pack_start(browse_btn, False, False, 0)

        grid.attach(key_box, 1, row, 1, 1)
        self.key_row = row
        row += 1

        # Password (shown when auth_type is 'password')
        self.password_label = Gtk.Label(label="Password:", halign=Gtk.Align.END)
        grid.attach(self.password_label, 0, row, 1, 1)

        self.password_entry = Gtk.Entry()
        self.password_entry.set_visibility(False)
        self.password_entry.set_text(self.server.get("password", ""))
        self.password_entry.set_placeholder_text("Enter password")
        grid.attach(self.password_entry, 1, row, 1, 1)
        self.password_row = row
        row += 1

        # Description
        grid.attach(Gtk.Label(label="Description:", halign=Gtk.Align.END), 0, row, 1, 1)
        self.desc_entry = Gtk.Entry()
        self.desc_entry.set_text(self.server.get("description", ""))
        grid.attach(self.desc_entry, 1, row, 1, 1)

    def _on_auth_changed(self, combo):
        """Handle authentication type change"""
        auth_type = combo.get_active_id()

        if auth_type == "password":
            # Show password, hide key
            self.password_label.show()
            self.password_entry.show()
            self.key_label.hide()
            self.key_entry.hide()
            self.key_entry.get_parent().hide()
        else:
            # Show key, hide password
            self.key_label.show()
            self.key_entry.show()
            self.key_entry.get_parent().show()
            self.password_label.hide()
            self.password_entry.hide()

    def _browse_key_file(self, widget):
        """Open file chooser for SSH key"""
        dialog = Gtk.FileChooserDialog(
            title="Select SSH Key File", parent=self, action=Gtk.FileChooserAction.OPEN
        )
        dialog.add_buttons(
            Gtk.STOCK_CANCEL,
            Gtk.ResponseType.CANCEL,
            Gtk.STOCK_OPEN,
            Gtk.ResponseType.OK,
        )

        # Set default folder to ~/.ssh
        ssh_dir = os.path.expanduser("~/.ssh")
        if os.path.exists(ssh_dir):
            dialog.set_current_folder(ssh_dir)

        response = dialog.run()
        if response == Gtk.ResponseType.OK:
            self.key_entry.set_text(dialog.get_filename())

        dialog.destroy()

    def get_server_data(self):
        """
        Get server data from form

        Returns:
            dict: Server configuration dictionary
        """
        auth_type = self.auth_combo.get_active_id()

        data = {
            "name": self.name_entry.get_text(),
            "host": self.host_entry.get_text(),
            "port": int(self.port_entry.get_text() or 22),
            "user": self.user_entry.get_text() or "root",
            "description": self.desc_entry.get_text(),
            "auth_type": auth_type,
        }

        if auth_type == "password":
            data["password"] = self.password_entry.get_text()
            data["key_file"] = ""
        else:
            data["key_file"] = self.key_entry.get_text()
            data["password"] = ""

        return data
