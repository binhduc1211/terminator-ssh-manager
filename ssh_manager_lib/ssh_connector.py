#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SSH Connection Handler with Authentication Support
Manages SSH connections with password and key file authentication
"""

import gi

gi.require_version("Gtk", "3.0")
import os

from gi.repository import Gdk, GLib, Gtk
from terminatorlib.util import err


class SSHConnector:
    """Handles SSH connections through terminal"""

    @staticmethod
    def connect(terminal, server):
        """
        Connect to SSH server

        Args:
            terminal: Terminator terminal instance
            server (dict): Server configuration

        Returns:
            bool: True if connection attempt was successful, False otherwise
        """
        host = server.get("host", "")
        if not host:
            err("Server host is empty")
            return False

        auth_type = server.get("auth_type", "key")

        if auth_type == "password":
            # Handle password authentication
            return SSHConnector._connect_with_password(terminal, server)
        else:
            # Handle key authentication
            return SSHConnector._connect_with_key(terminal, server)

    @staticmethod
    def _connect_with_key(terminal, server):
        """Connect using SSH key"""
        ssh_command = SSHConnector.build_command(server)
        return SSHConnector._execute_command(terminal, ssh_command)

    @staticmethod
    def _connect_with_password(terminal, server):
        """
        Connect using password authentication
        Steps:
        1. Send SSH command
        2. Wait for password prompt
        3. Auto-fill password
        4. Wait for user to press Enter
        """
        ssh_command = SSHConnector.build_command(server)
        password = server.get("password", "")

        vte = terminal.get_vte()

        try:
            # Step 1: Send SSH command
            SSHConnector._feed_to_terminal(vte, ssh_command + "\n")

            # Step 2 & 3: Wait for password prompt, then send password
            if password:
                # Wait 1.5 seconds for password prompt to appear
                GLib.timeout_add(
                    1500, lambda: SSHConnector._send_password(vte, password)
                )

            return True

        except Exception as e:
            err(f"Failed to connect with password: {e}")
            return False

    @staticmethod
    def _send_password(vte, password):
        """Send password to terminal and press Enter"""
        try:
            SSHConnector._feed_to_terminal(vte, password + "\n")
            return False  # Don't repeat the timeout
        except Exception as e:
            err(f"Failed to send password: {e}")
            return False

    @staticmethod
    def _execute_command(terminal, command):
        """Execute command in terminal"""
        try:
            # Method 1: Use terminal's execute method (most reliable)
            if hasattr(terminal, "execute"):
                terminal.execute(command)
                return True

            # Method 2: Use vte feed
            vte = terminal.get_vte()
            SSHConnector._feed_to_terminal(vte, command + "\n")
            return True

        except Exception as e:
            err(f"Failed to execute command: {e}")
            return False

    @staticmethod
    def _feed_to_terminal(vte, text):
        """
        Feed text to VTE terminal
        Tries multiple methods for compatibility
        """
        try:
            # Try feed_child_binary (newer VTE versions)
            vte.feed_child_binary(text.encode("utf-8"))
        except AttributeError:
            try:
                # Try feed_child (older VTE versions)
                vte.feed_child(text.encode("utf-8"), -1)
            except Exception:
                # Fallback to clipboard paste
                clipboard = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
                clipboard.set_text(text, -1)
                vte.paste_clipboard()

    @staticmethod
    def build_command(server):
        """
        Build SSH command string with authentication options

        Args:
            server (dict): Server configuration

        Returns:
            str: SSH command string
        """
        port = server.get("port", 22)
        user = server.get("user", "root")
        host = server.get("host", "")
        auth_type = server.get("auth_type", "key")

        # Start with base command
        cmd_parts = ["ssh"]

        # Add port
        if port != 22:
            cmd_parts.extend(["-p", str(port)])

        # Add authentication options
        if auth_type == "key":
            key_file = server.get("key_file", "").strip()
            if key_file:
                # Expand ~ to home directory
                key_file = os.path.expanduser(key_file)
                cmd_parts.extend(["-i", key_file])

        # For password auth, we don't add any special flags
        # Just let SSH prompt for password naturally

        # Add user@host
        cmd_parts.append(f"{user}@{host}")

        return " ".join(cmd_parts)

    @staticmethod
    def validate_server(server):
        """
        Validate server configuration

        Args:
            server (dict): Server configuration

        Returns:
            tuple: (bool, str) - (is_valid, error_message)
        """
        if not server.get("host"):
            return False, "Host is required"

        if not server.get("user"):
            return False, "User is required"

        try:
            port = int(server.get("port", 22))
            if port < 1 or port > 65535:
                return False, "Port must be between 1 and 65535"
        except ValueError:
            return False, "Port must be a valid number"

        auth_type = server.get("auth_type", "key")
        if auth_type == "key":
            key_file = server.get("key_file", "").strip()
            if key_file:
                key_file = os.path.expanduser(key_file)
                if not os.path.exists(key_file):
                    return False, f"SSH key file not found: {key_file}"
        elif auth_type == "password":
            if not server.get("password"):
                return False, "Password is required when using password authentication"

        return True, ""
